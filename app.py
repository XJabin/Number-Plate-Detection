import cv2
import os
import logging
import numpy as np
from flask import Flask, render_template, jsonify, Response, request
from model import NumberPlateModel
from camera import Camera
from uti import setup_logging

# Configure logging
setup_logging()
logger = logging.getLogger(__name__)

# Initialize camera and model
camera = Camera()
model = NumberPlateModel()

app = Flask(__name__)

# Configure upload folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/video_feed')
def video_feed():
    """Video streaming route."""
    def generate():
        while True:
            success, frame = camera.get_frame()
            if not success:
                break

            # Detect number plate in the frame
            plate = model.detect(frame)
            cv2.putText(frame, plate, (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            # Convert frame to JPEG
            _, jpeg = cv2.imencode('.jpg', frame)
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n\r\n')

    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/detect')
def detect():
    """Detect number plates from the current camera frame."""
    success, frame = camera.get_frame()
    if not success:
        return jsonify({
            'status': 'error',
            'message': 'Camera not available. Try uploading an image instead.'
        })

    plate = model.detect(frame)
    return jsonify({
        'status': 'success',
        'plate': plate
    })


@app.route('/start_training')
def start_training():
    """Route to train the model."""
    if model.train():
        return jsonify({'status': 'success', 'message': 'Model trained successfully'})
    return jsonify({'status': 'error', 'message': 'Model training failed. Check that data/ folder exists with labeled images.'})


@app.route('/train_model')
def train_model():
    """Alias route for backward compatibility."""
    return start_training()


@app.route('/upload', methods=['POST'])
def upload_image():
    """Upload an image for number plate detection."""
    if 'image' not in request.files:
        return jsonify({'status': 'error', 'message': 'No image file provided'})

    file = request.files['image']
    if file.filename == '':
        return jsonify({'status': 'error', 'message': 'No file selected'})

    try:
        # Read image from upload
        file_bytes = np.frombuffer(file.read(), np.uint8)
        frame = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        if frame is None:
            return jsonify({'status': 'error', 'message': 'Could not read the image'})

        plate = model.detect(frame)
        return jsonify({
            'status': 'success',
            'plate': plate,
            'message': 'Image processed successfully'
        })
    except Exception as e:
        logger.error(f"Upload processing error: {str(e)}")
        return jsonify({'status': 'error', 'message': f'Processing error: {str(e)}'})


@app.route('/status')
def status():
    """Check system status."""
    camera_ok = camera.video_capture is not None and camera.video_capture.isOpened() if camera.video_capture else False
    return jsonify({
        'status': 'success',
        'model_trained': model.trained,
        'camera_available': camera_ok
    })


if __name__ == "__main__":
    camera_available = camera.open_camera()
    if not camera_available:
        logger.warning("Camera not available. Image upload mode only.")
    else:
        logger.info("Camera ready for live detection.")

    print("\n" + "=" * 50)
    print("  Nepali Number Plate Detection System")
    print("=" * 50)
    print(f"  Camera: {'Ready' if camera_available else 'Not available (upload mode)'}")
    print(f"  Model:  {'Loaded' if model.trained else 'Not trained'}")
    print(f"  Server: http://127.0.0.1:5000")
    print("=" * 50 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
