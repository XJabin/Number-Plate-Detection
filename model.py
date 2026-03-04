import os
import cv2
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
import logging

class NumberPlateModel:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.model = None
        self.trained = False
        
        # Paths for model saving/loading
        self.models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
        os.makedirs(self.models_dir, exist_ok=True)
        self.model_path = os.path.join(self.models_dir, "number_plate_model.h5")
        
        # Try loading an existing model
        if os.path.exists(self.model_path):
            try:
                self.model = tf.keras.models.load_model(self.model_path)
                self.trained = True
                self.logger.info("Pretrained model loaded successfully.")
            except Exception as e:
                self.logger.error(f"Failed to load model: {str(e)}")
        else:
            self.logger.info("No pretrained model found. Training required.")

    def build_model(self):
        """Define a CNN for number plate character detection."""
        model = Sequential([
            Conv2D(32, (3, 3), activation='relu', input_shape=(64, 128, 1)),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(64, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Conv2D(128, (3, 3), activation='relu'),
            BatchNormalization(),
            MaxPooling2D(2, 2),
            
            Flatten(),
            Dense(256, activation='relu'),
            Dropout(0.5),
            Dense(128, activation='relu'),
            Dropout(0.3),
            Dense(10, activation='softmax')  # 10 classes for digits (0-9)
        ])
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        return model

    def load_data(self):
        """Load training data from the dataset folder."""
        data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        if not os.path.exists(data_dir):
            self.logger.error("Dataset directory 'data/' not found!")
            return None, None

        X, y = [], []
        for filename in os.listdir(data_dir):
            if not filename.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                continue
            try:
                img_path = os.path.join(data_dir, filename)
                img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                if img is None:
                    self.logger.warning(f"Could not read image: {filename}")
                    continue
                img = cv2.resize(img, (128, 64)) / 255.0  # Normalize
                label = int(filename.split('_')[0])  # Extract label from filename
                X.append(img)
                y.append(label)
            except Exception as e:
                self.logger.warning(f"Error processing {filename}: {str(e)}")
                continue

        if len(X) == 0:
            self.logger.error("No valid training images found!")
            return None, None

        X = np.array(X).reshape(-1, 64, 128, 1)  # Reshape for CNN
        y = np.array(y)
        self.logger.info(f"Loaded {len(X)} training samples.")
        return X, y

    def train(self):
        """Train the CNN model on the dataset."""
        self.logger.info("Starting training process.")
        X_train, y_train = self.load_data()
        if X_train is None or y_train is None:
            self.logger.error("Training data is not loaded properly.")
            return False

        try:
            self.model = self.build_model()
            self.model.fit(
                X_train, y_train,
                epochs=20,
                batch_size=16,
                validation_split=0.2,
                verbose=1
            )
            self.model.save(self.model_path)
            self.trained = True
            self.logger.info("Model trained and saved successfully.")
            return True
        except Exception as e:
            self.logger.error(f"Training failed: {str(e)}")
            return False

    def detect(self, frame):
        """Detect number plates in the provided frame."""
        if not self.trained or self.model is None:
            return "Model not trained"

        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            resized = cv2.resize(gray, (128, 64)) / 255.0  # Normalize
            input_img = np.expand_dims(resized, axis=(0, -1))  # Reshape for model
            prediction = self.model.predict(input_img, verbose=0)
            detected_digit = np.argmax(prediction)
            confidence = float(np.max(prediction)) * 100
            return f"{detected_digit} ({confidence:.1f}%)"
        except Exception as e:
            self.logger.error(f"Detection error: {str(e)}")
            return "Detection error"
