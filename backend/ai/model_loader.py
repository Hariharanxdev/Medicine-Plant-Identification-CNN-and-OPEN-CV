import os
import tensorflow as tf
from django.conf import settings


MODEL_PATH = os.path.join(
    settings.BASE_DIR,
    "model",
    "medicinal_plant_model.keras"
)


_model = None


def load_model():
    global _model

    if _model is None:

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"CNN model not found: {MODEL_PATH}"
            )

        _model = tf.keras.models.load_model(MODEL_PATH)

    return _model