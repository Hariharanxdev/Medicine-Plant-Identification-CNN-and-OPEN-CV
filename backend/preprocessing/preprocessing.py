import cv2
import numpy as np


IMAGE_SIZE = (224, 224)


def preprocess_image(image_path):
    """
    Read and preprocess an image using OpenCV.

    The saved MobileNetV2 model already contains
    MobileNetV2 preprocess_input(), so this function
    only performs OpenCV preprocessing and /255 normalization.
    """

    # Read image
    image = cv2.imread(
        image_path
    )

    if image is None:
        raise ValueError(
            "Unable to read image."
        )

    # BGR -> RGB
    image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    # Resize
    image = cv2.resize(
        image,
        IMAGE_SIZE,
        interpolation=cv2.INTER_AREA
    )

    # Float32
    image = image.astype(
        np.float32
    )

    # Normalize to 0-1
    image = image / 255.0

    # Add batch dimension
    image = np.expand_dims(
        image,
        axis=0
    )

    return image