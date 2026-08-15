'''import json
import numpy as np
import tensorflow as tf
from PIL import Image


# ==============================
# File Paths
# ==============================

MODEL_PATH = "training/models/medicinal_plant_model.keras"
CLASS_NAMES_PATH = "training/models/class_names.json"
IMAGE_PATH = "test_images/tulsi.jpg"


# ==============================
# Load Trained Model
# ==============================

print("Loading model...")

model = tf.keras.models.load_model(MODEL_PATH)

print("Model loaded successfully.")


# ==============================
# Load Class Names
# ==============================

with open(CLASS_NAMES_PATH, "r") as f:
    class_names = json.load(f)


# ==============================
# Load and Preprocess Image
# ==============================

image = Image.open(IMAGE_PATH).convert("RGB")

# Resize image
image = image.resize((224, 224))

# Convert image to NumPy array
image_array = np.array(image, dtype=np.float32)

# Normalize pixel values
image_array = image_array / 255.0

# Add batch dimension
image_array = np.expand_dims(image_array, axis=0)


# ==============================
# Make Prediction
# ==============================

print("Predicting...")

predictions = model.predict(image_array, verbose=0)

# Get top 5 predictions
top_indices = np.argsort(predictions[0])[-5:][::-1]


# ==============================
# Display Results
# ==============================

print("\n" + "=" * 40)
print("       MEDICINAL PLANT PREDICTION")
print("=" * 40)

for rank, index in enumerate(top_indices, start=1):

    plant_name = class_names[index]
    confidence = predictions[0][index] * 100

    print(
        f"{rank}. {plant_name:<20} "
        f"{confidence:.2f}%"
    )

print("=" * 40)

# Best prediction
best_index = top_indices[0]

print(f"\nPredicted Plant : {class_names[best_index]}")
print(f"Confidence      : {predictions[0][best_index] * 100:.2f}%")'''

import json
import numpy as np
import tensorflow as tf
from PIL import Image


# ==============================
# File Paths
# ==============================

MODEL_PATH = "training/models/medicinal_plant_model.keras"
CLASS_NAMES_PATH = "training/models/class_names.json"
IMAGE_PATH = "test_images/tulsi.jpg"


# ==============================
# Load Model
# ==============================

print("Loading model...")

model = tf.keras.models.load_model(MODEL_PATH)

print("Model loaded successfully.")


# ==============================
# Load Class Names
# ==============================

with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
    class_names = json.load(f)


# ==============================
# Load Image
# ==============================

image = Image.open(IMAGE_PATH).convert("RGB")

# Same image size used during training
image = image.resize((224, 224))

# Convert to NumPy
image_array = np.array(image, dtype=np.float32)

# Same preprocessing used before the model
image_array = image_array / 255.0

# Add batch dimension
image_array = np.expand_dims(image_array, axis=0)


# ==============================
# Prediction
# ==============================

print("Predicting...")

predictions = model.predict(image_array, verbose=0)

# Top 5 predictions
top_indices = np.argsort(predictions[0])[-5:][::-1]


# ==============================
# Display Results
# ==============================

print("\n" + "=" * 45)
print("       MEDICINAL PLANT PREDICTION")
print("=" * 45)

for rank, index in enumerate(top_indices, start=1):

    plant_name = class_names[index]
    confidence = predictions[0][index] * 100

    print(
        f"{rank}. {plant_name:<20} "
        f"{confidence:.2f}%"
    )

print("=" * 45)

best_index = top_indices[0]

print(
    f"\nPredicted Plant : "
    f"{class_names[best_index]}"
)

print(
    f"Confidence      : "
    f"{predictions[0][best_index] * 100:.2f}%"
)