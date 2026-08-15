import cv2
import numpy as np


IMAGE_SIZE = (224, 224)


def preprocess_camera_frame(image_path):
    """
    Preprocess a camera frame using the same basic
    preprocessing as the working upload prediction.

    OpenCV:
    1. Read image
    2. BGR -> RGB
    3. Resize to 224x224
    4. Normalize 0-1
    5. Add batch dimension
    """

    # ======================================================
    # Read image
    # ======================================================

    image = cv2.imread(
        str(image_path)
    )

    if image is None:
        return {
            "detected": False,
            "reason": "Unable to read camera frame."
        }

    # ======================================================
    # BGR -> RGB
    # ======================================================

    image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    # ======================================================
    # Resize
    # ======================================================

    image = cv2.resize(
        image,
        IMAGE_SIZE,
        interpolation=cv2.INTER_AREA
    )

    # ======================================================
    # Convert to float32
    # ======================================================

    image = image.astype(
        np.float32
    )

    # ======================================================
    # Normalize 0-255 -> 0-1
    # ======================================================

    image = image / 255.0

    # ======================================================
    # Add batch dimension
    # ======================================================

    image = np.expand_dims(
        image,
        axis=0
    )

    # ======================================================
    # Return
    # ======================================================

    return {
        "detected": True,
        "image": image
    }