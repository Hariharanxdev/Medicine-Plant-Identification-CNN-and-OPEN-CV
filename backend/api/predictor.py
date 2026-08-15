import json
from pathlib import Path

import cv2
import numpy as np
import tensorflow as tf

from preprocessing.camera_preprocessing import (
    preprocess_camera_frame
)


# ============================================================
# Paths
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR
    / "model"
    / "medicinal_plant_model.keras"
)

CLASS_NAMES_PATH = (
    BASE_DIR
    / "model"
    / "class_names.json"
)


# ============================================================
# Load model
# ============================================================

print("Loading medicinal plant model...")

model = tf.keras.models.load_model(
    MODEL_PATH
)

print(
    "Medicinal plant model loaded successfully."
)


# ============================================================
# Load class names
# ============================================================

with open(
    CLASS_NAMES_PATH,
    "r",
    encoding="utf-8"
) as file:

    CLASS_NAMES = json.load(file)


print(
    f"Loaded {len(CLASS_NAMES)} plant classes."
)


# ============================================================
# Upload preprocessing
# ============================================================

def preprocess_upload_image(image_path):

    image = cv2.imread(
        str(image_path)
    )

    if image is None:

        raise ValueError(
            "Invalid or unreadable image file."
        )

    # BGR -> RGB
    image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    # Resize
    image = cv2.resize(
        image,
        (224, 224),
        interpolation=cv2.INTER_AREA
    )

    # Float32
    image = image.astype(
        np.float32
    )

    # Normalize 0-1
    image = image / 255.0

    # Batch dimension
    image = np.expand_dims(
        image,
        axis=0
    )

    return image


# ============================================================
# Prediction
# ============================================================

def predict_plant(
    image_path,
    source="upload"
):

    # ========================================================
    # CAMERA
    # ========================================================

    if source == "camera":

        print(
            "Using camera preprocessing..."
        )

        camera_result = (
            preprocess_camera_frame(
                image_path
            )
        )

        if not camera_result["detected"]:

            return {
                "plant": None,
                "confidence": 0,
                "detected": False,
                "message": camera_result.get(
                    "reason",
                    "No plant detected."
                )
            }

        image = camera_result["image"]

    # ========================================================
    # UPLOAD
    # ========================================================

    else:

        print(
            "Using upload preprocessing..."
        )

        image = preprocess_upload_image(
            image_path
        )

    # ========================================================
    # MODEL PREDICTION
    # ========================================================

    predictions = model.predict(
        image,
        verbose=0
    )

    probabilities = predictions[0]

    # ========================================================
    # TOP PREDICTION
    # ========================================================

    predicted_index = int(
        np.argmax(
            probabilities
        )
    )

    confidence = float(
        probabilities[
            predicted_index
        ]
    )

    confidence_percentage = round(
        confidence * 100,
        2
    )

    # ========================================================
    # Validate class
    # ========================================================

    if predicted_index >= len(
        CLASS_NAMES
    ):

        raise ValueError(
            f"Invalid predicted class index: "
            f"{predicted_index}"
        )

    plant_name = CLASS_NAMES[
        predicted_index
    ]

    # ========================================================
    # TOP 3
    # ========================================================

    top_indices = np.argsort(
        probabilities
    )[-3:][::-1]

    top_predictions = []

    for index in top_indices:

        index = int(index)

        top_predictions.append(
            {
                "plant": CLASS_NAMES[
                    index
                ],
                "confidence": round(
                    float(
                        probabilities[
                            index
                        ]
                    ) * 100,
                    2
                )
            }
        )

    # ========================================================
    # Console output
    # ========================================================

    print(
        f"Source: {source}"
    )

    print(
        f"Predicted plant: "
        f"{plant_name}"
    )

    print(
        f"Confidence: "
        f"{confidence_percentage}%"
    )

    print(
        "Top predictions:"
    )

    for prediction in top_predictions:

        print(
            f"  {prediction['plant']}: "
            f"{prediction['confidence']}%"
        )

    # ========================================================
    # Return
    # ========================================================

    return {
        "plant": plant_name,
        "confidence": confidence_percentage,
        "detected": True,
        "top_predictions":
            top_predictions
    }