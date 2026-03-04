# 🚗 Nepali Number Plate Detection System

An AI-powered web application for detecting and recognizing **Nepalese vehicle number plates** in real-time using Computer Vision and Deep Learning.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13%2B-orange?logo=tensorflow)
![Flask](https://img.shields.io/badge/Flask-2.3%2B-black?logo=flask)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-green?logo=opencv)

---

## ✨ Features

- 🎥 **Live Camera Feed** – Real-time number plate detection from webcam
- 📤 **Image Upload** – Detect number plates from uploaded images (no camera needed)
- 🧠 **CNN Model** – Deep learning model with BatchNormalization and Dropout for accuracy
- 📋 **Detection History** – Tracks the last 10 detected plates
- 🌙 **Dark Mode UI** – Modern, premium dark theme with gradient animations
- 🔄 **Model Training** – Train the model directly from the web interface

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python, Flask |
| ML Framework | TensorFlow / Keras |
| Computer Vision | OpenCV |
| Frontend | HTML5, Bootstrap 5, Vanilla JS |
| Model Architecture | CNN (Conv2D + BatchNorm + Dense) |

---

## 🚀 Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/XJabin/vehicle_number_plate_detection.git
cd vehicle_number_plate_detection
```

### 2. Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the application
```bash
python app.py
```

Then open your browser at: **http://127.0.0.1:5000**

---

## 📂 Project Structure

```
vehicle_number_plate_detection/
├── app.py              # Main Flask application
├── model.py            # CNN model definition & training
├── camera.py           # Camera capture handler
├── uti.py              # Logging utility
├── requirements.txt    # Python dependencies
├── templates/
│   ├── base.html       # Base HTML template
│   └── index.html      # Main page
├── Static/
│   ├── css/custom.css  # Custom styles
│   └── js/app.js       # Frontend JavaScript
├── data/               # Training images (see below)
└── models/             # Saved model files (auto-created)
```

---

## 🏋️ Training the Model

1. Create a `data/` folder in the project root
2. Add labeled training images named as `<label>_<anything>.jpg`  
   (e.g., `0_plate1.jpg`, `5_plate2.jpg`)
3. Click **"Train Model"** in the web interface, or it will train automatically on startup
4. The trained model is saved to `models/number_plate_model.h5`

---

## 📸 Usage

### With Camera
1. Connect a webcam
2. Start the server: `python app.py`
3. Click **Start Detection** in the UI

### Without Camera (Upload Mode)
1. Start the server: `python app.py`
2. Use the **Upload Image** section to test with photos of number plates

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 👤 Author

**XJabin** – [github.com/XJabin](https://github.com/XJabin)
