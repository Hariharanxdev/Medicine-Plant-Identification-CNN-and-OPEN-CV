import json
from pathlib import Path

import cv2
import numpy as np


# ==========================================================
# Paths
# ==========================================================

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


# ==========================================================
# Load model
# ==========================================================

print("Loading medicinal plant model...")

import tensorflow as tf

model = tf.keras.models.load_model(
    MODEL_PATH
)

print("Model loaded successfully.")


# ==========================================================
# Load EXACT class names used during training
# ==========================================================

with open(
    CLASS_NAMES_PATH,
    "r",
    encoding="utf-8"
) as file:

    CLASS_NAMES = json.load(file)


print(
    f"Loaded {len(CLASS_NAMES)} class names."
)

print("Class mapping:")

for index, name in enumerate(CLASS_NAMES):
    print(f"{index}: {name}")


# ==========================================================
# Preprocess image
# ==========================================================

def preprocess_image(image_path):

    image = cv2.imread(
        image_path
    )

    if image is None:
        raise ValueError(
            "Unable to read image."
        )

    # BGR → RGB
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

    # IMPORTANT:
    # This must match your training preprocessing.
    image = image / 255.0

    # Batch dimension
    image = np.expand_dims(
        image,
        axis=0
    )

    return image


# ==========================================================
# Predict plant
# ==========================================================

def predict_plant(image_path):

    image = preprocess_image(
        image_path
    )

    predictions = model.predict(
        image,
        verbose=0
    )

    probabilities = predictions[0]

    predicted_index = int(
        np.argmax(probabilities)
    )

    confidence = float(
        probabilities[predicted_index]
    )

    # Safety check
    if predicted_index >= len(
        CLASS_NAMES
    ):
        raise ValueError(
            f"Model predicted class index "
            f"{predicted_index}, but only "
            f"{len(CLASS_NAMES)} class names exist."
        )

    plant_name = CLASS_NAMES[
        predicted_index
    ]

    # ------------------------------------------------------
    # Top 3 predictions
    # ------------------------------------------------------

    top_indices = np.argsort(
        probabilities
    )[-3:][::-1]

    top_predictions = []

    for index in top_indices:

        top_predictions.append(
            {
                "plant": CLASS_NAMES[
                    int(index)
                ],
                "confidence": round(
                    float(
                        probabilities[index]
                    ) * 100,
                    2
                )
            }
        )

    return {
        "plant": plant_name,
        "confidence": round(
            confidence * 100,
            2
        ),
        "top_predictions":
            top_predictions
    }