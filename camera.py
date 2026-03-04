import cv2
import logging

logger = logging.getLogger(__name__)


class Camera:
    def __init__(self):
        self.video_capture = None

    def open_camera(self, camera_index=0):
        """Open the camera for capturing video."""
        try:
            self.video_capture = cv2.VideoCapture(camera_index)
            if not self.video_capture.isOpened():
                logger.warning(f"Could not open camera at index {camera_index}")
                return False
            logger.info(f"Camera opened successfully at index {camera_index}")
            return True
        except Exception as e:
            logger.error(f"Error opening camera: {str(e)}")
            return False

    def get_frame(self):
        """Capture a frame from the video feed."""
        if self.video_capture is None or not self.video_capture.isOpened():
            return False, None

        success, frame = self.video_capture.read()
        if not success:
            return False, None

        return True, frame

    def release(self):
        """Release the camera resource."""
        if self.video_capture is not None and self.video_capture.isOpened():
            self.video_capture.release()
            logger.info("Camera released.")

    def __del__(self):
        self.release()
