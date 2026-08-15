import json
from pathlib import Path

import cv2
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "dataset"
MODEL_DIR = BASE_DIR / "training" / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32

# First training phase
INITIAL_EPOCHS = 20

# Fine-tuning phase
FINE_TUNE_EPOCHS = 15

RANDOM_STATE = 42

SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".webp",
}


# ============================================================
# REPRODUCIBILITY
# ============================================================

np.random.seed(RANDOM_STATE)
tf.random.set_seed(RANDOM_STATE)


# ============================================================
# COLLECT IMAGE PATHS
# ============================================================

def collect_image_paths():

    class_names = sorted([
        folder.name
        for folder in DATASET_DIR.iterdir()
        if folder.is_dir()
    ])

    print("\nDetected classes:")

    for index, class_name in enumerate(class_names):
        print(f"{index}: {class_name}")

    print(f"\nTotal classes: {len(class_names)}")

    image_paths = []
    labels = []

    class_to_index = {
        class_name: index
        for index, class_name in enumerate(class_names)
    }

    print("\nCollecting image paths...")

    for class_name in class_names:

        class_dir = DATASET_DIR / class_name

        files = [
            file
            for file in class_dir.iterdir()
            if file.is_file()
            and file.suffix.lower() in SUPPORTED_EXTENSIONS
        ]

        print(
            f"{class_name:<20} : {len(files)} images"
        )

        for image_path in files:

            image_paths.append(str(image_path))

            labels.append(
                class_to_index[class_name]
            )

    image_paths = np.array(image_paths)

    labels = np.array(
        labels,
        dtype=np.int32
    )

    return image_paths, labels, class_names


# ============================================================
# IMAGE LOADER
# ============================================================

def load_image(image_path):

    image = cv2.imread(image_path)

    if image is None:
        raise ValueError(
            f"Could not read image: {image_path}"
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

    # Normalize to 0-1
    image = image.astype(
        np.float32
    ) / 255.0

    return image


# ============================================================
# DATA GENERATOR
# ============================================================

class PlantDataGenerator(
    tf.keras.utils.Sequence
):

    def __init__(
        self,
        image_paths,
        labels,
        batch_size=32,
        shuffle=True
    ):

        self.image_paths = image_paths
        self.labels = labels
        self.batch_size = batch_size
        self.shuffle = shuffle

        self.indices = np.arange(
            len(self.image_paths)
        )

        self.on_epoch_end()

    def __len__(self):

        return int(
            np.ceil(
                len(self.image_paths)
                / self.batch_size
            )
        )

    def __getitem__(self, index):

        start = index * self.batch_size

        end = min(
            start + self.batch_size,
            len(self.image_paths)
        )

        batch_indices = self.indices[
            start:end
        ]

        batch_images = []
        batch_labels = []

        for idx in batch_indices:

            image_path = self.image_paths[idx]

            try:

                image = load_image(
                    image_path
                )

                batch_images.append(
                    image
                )

                batch_labels.append(
                    self.labels[idx]
                )

            except Exception as error:

                print(
                    f"Skipping image: "
                    f"{image_path}"
                )

                print(
                    f"Reason: {error}"
                )

        if not batch_images:

            raise ValueError(
                "No valid images found "
                "in this batch."
            )

        batch_images = np.array(
            batch_images,
            dtype=np.float32
        )

        batch_labels = np.array(
            batch_labels,
            dtype=np.int32
        )

        return (
            batch_images,
            batch_labels
        )

    def on_epoch_end(self):

        if self.shuffle:

            np.random.shuffle(
                self.indices
            )


# ============================================================
# BUILD MODEL
# ============================================================

def build_model(num_classes):

    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights="imagenet"
    )

    # Freeze pretrained layers initially
    base_model.trainable = False

    inputs = tf.keras.Input(
        shape=(224, 224, 3)
    )

    # --------------------------------------------------------
    # DATA AUGMENTATION
    # --------------------------------------------------------

    x = tf.keras.layers.RandomFlip(
        "horizontal"
    )(inputs)

    x = tf.keras.layers.RandomRotation(
        0.10
    )(x)

    x = tf.keras.layers.RandomZoom(
        0.10
    )(x)

    x = tf.keras.layers.RandomContrast(
        0.10
    )(x)

    # --------------------------------------------------------
    # MOBILENETV2 PREPROCESSING
    # --------------------------------------------------------

    x = tf.keras.applications.mobilenet_v2.preprocess_input(
        x * 255.0
    )

    # --------------------------------------------------------
    # PRETRAINED MODEL
    # --------------------------------------------------------

    x = base_model(
        x,
        training=False
    )

    # --------------------------------------------------------
    # CLASSIFICATION HEAD
    # --------------------------------------------------------

    x = tf.keras.layers.GlobalAveragePooling2D()(x)

    x = tf.keras.layers.Dropout(
        0.3
    )(x)

    x = tf.keras.layers.Dense(
        256,
        activation="relu"
    )(x)

    x = tf.keras.layers.Dropout(
        0.3
    )(x)

    outputs = tf.keras.layers.Dense(
        num_classes,
        activation="softmax"
    )(x)

    model = tf.keras.Model(
        inputs,
        outputs
    )

    model.compile(
        optimizer=tf.keras.optimizers.Adam(
            learning_rate=0.0001
        ),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )

    return model, base_model


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)

    print(
        "MEDICINAL PLANT IDENTIFICATION"
    )

    print(
        "MobileNetV2 + CNN Fine-Tuning"
    )

    print("=" * 60)

    # --------------------------------------------------------
    # Collect dataset
    # --------------------------------------------------------

    image_paths, labels, class_names = (
        collect_image_paths()
    )

    print(
        "\nDataset information:"
    )

    print(
        f"Total images: {len(image_paths)}"
    )

    print(
        f"Total classes: {len(class_names)}"
    )

    # --------------------------------------------------------
    # Train / Validation / Test split
    # --------------------------------------------------------

    (
        train_paths,
        temp_paths,
        train_labels,
        temp_labels
    ) = train_test_split(

        image_paths,
        labels,

        test_size=0.30,

        random_state=RANDOM_STATE,

        stratify=labels
    )

    (
        val_paths,
        test_paths,
        val_labels,
        test_labels
    ) = train_test_split(

        temp_paths,
        temp_labels,

        test_size=0.50,

        random_state=RANDOM_STATE,

        stratify=temp_labels
    )

    print(
        "\nDataset split:"
    )

    print(
        f"Training   : {len(train_paths)}"
    )

    print(
        f"Validation : {len(val_paths)}"
    )

    print(
        f"Testing    : {len(test_paths)}"
    )

    # --------------------------------------------------------
    # Create generators
    # --------------------------------------------------------

    train_generator = PlantDataGenerator(
        train_paths,
        train_labels,
        batch_size=BATCH_SIZE,
        shuffle=True
    )

    validation_generator = PlantDataGenerator(
        val_paths,
        val_labels,
        batch_size=BATCH_SIZE,
        shuffle=False
    )

    test_generator = PlantDataGenerator(
        test_paths,
        test_labels,
        batch_size=BATCH_SIZE,
        shuffle=False
    )

    # --------------------------------------------------------
    # Build model
    # --------------------------------------------------------

    model, base_model = build_model(
        len(class_names)
    )

    print(
        "\nCNN architecture:"
    )

    model.summary()

    # --------------------------------------------------------
    # Model path
    # --------------------------------------------------------

    model_path = (
        MODEL_DIR
        / "medicinal_plant_model.keras"
    )

    # --------------------------------------------------------
    # Phase 1 callbacks
    # --------------------------------------------------------

    callbacks = [

        tf.keras.callbacks.ModelCheckpoint(

            filepath=str(
                model_path
            ),

            monitor="val_accuracy",

            save_best_only=True,

            verbose=1
        ),

        tf.keras.callbacks.EarlyStopping(

            monitor="val_loss",

            patience=5,

            restore_best_weights=True,

            verbose=1
        ),

        tf.keras.callbacks.ReduceLROnPlateau(

            monitor="val_loss",

            factor=0.5,

            patience=2,

            min_lr=1e-7,

            verbose=1
        )
    ]

    # ========================================================
    # PHASE 1 — TRAIN CLASSIFICATION HEAD
    # ========================================================

    print(
        "\n"
        + "=" * 60
    )

    print(
        "PHASE 1: TRAINING WITH FROZEN MOBILENETV2"
    )

    print(
        "=" * 60
    )

    history_initial = model.fit(

        train_generator,

        validation_data=validation_generator,

        epochs=INITIAL_EPOCHS,

        callbacks=callbacks,

        verbose=1
    )

    # ========================================================
    # PHASE 2 — FINE TUNING
    # ========================================================

    print(
        "\n"
        + "=" * 60
    )

    print(
        "PHASE 2: FINE-TUNING MOBILENETV2"
    )

    print(
        "=" * 60
    )

    # Unfreeze MobileNetV2
    base_model.trainable = True

    # Freeze the first 100 layers
    # Fine-tune only the deeper layers
    for layer in base_model.layers[:100]:

        layer.trainable = False

    # Recompile with smaller learning rate
    model.compile(

        optimizer=tf.keras.optimizers.Adam(
            learning_rate=1e-5
        ),

        loss="sparse_categorical_crossentropy",

        metrics=["accuracy"]
    )

    fine_tune_callbacks = [

        tf.keras.callbacks.ModelCheckpoint(

            filepath=str(
                model_path
            ),

            monitor="val_accuracy",

            save_best_only=True,

            verbose=1
        ),

        tf.keras.callbacks.EarlyStopping(

            monitor="val_loss",

            patience=5,

            restore_best_weights=True,

            verbose=1
        ),

        tf.keras.callbacks.ReduceLROnPlateau(

            monitor="val_loss",

            factor=0.5,

            patience=2,

            min_lr=1e-7,

            verbose=1
        )
    ]

    history_fine = model.fit(

        train_generator,

        validation_data=validation_generator,

        epochs=FINE_TUNE_EPOCHS,

        callbacks=fine_tune_callbacks,

        verbose=1
    )

    # ========================================================
    # LOAD BEST MODEL
    # ========================================================

    print(
        "\nLoading best saved model..."
    )

    model = tf.keras.models.load_model(
        model_path
    )

    # ========================================================
    # EVALUATION
    # ========================================================

    print(
        "\n"
        + "=" * 60
    )

    print(
        "MODEL EVALUATION"
    )

    print(
        "=" * 60
    )

    test_loss, test_accuracy = (
        model.evaluate(
            test_generator,
            verbose=1
        )
    )

    print(
        f"\nTest Accuracy: "
        f"{test_accuracy * 100:.2f}%"
    )

    print(
        f"Test Loss: "
        f"{test_loss:.4f}"
    )

    # ========================================================
    # CLASSIFICATION REPORT
    # ========================================================

    print(
        "\nGenerating predictions..."
    )

    predictions = model.predict(
        test_generator,
        verbose=1
    )

    predicted_classes = np.argmax(
        predictions,
        axis=1
    )

    true_classes = test_labels[
        :len(predicted_classes)
    ]

    print(
        "\nClassification Report:\n"
    )

    print(
        classification_report(

            true_classes,

            predicted_classes,

            labels=np.arange(
                len(class_names)
            ),

            target_names=class_names,

            zero_division=0
        )
    )

    # ========================================================
    # SAVE CLASS NAMES
    # ========================================================

    labels_path = (
        MODEL_DIR
        / "class_names.json"
    )

    with open(
        labels_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            class_names,
            file,
            indent=4
        )

    print(
        "\nClass labels saved to:"
    )

    print(
        labels_path
    )

    print(
        "\nModel saved to:"
    )

    print(
        model_path
    )

    # ========================================================
    # COMBINE TRAINING HISTORY
    # ========================================================

    accuracy = (
        history_initial.history["accuracy"]
        + history_fine.history["accuracy"]
    )

    val_accuracy = (
        history_initial.history["val_accuracy"]
        + history_fine.history["val_accuracy"]
    )

    loss = (
        history_initial.history["loss"]
        + history_fine.history["loss"]
    )

    val_loss = (
        history_initial.history["val_loss"]
        + history_fine.history["val_loss"]
    )

    # ========================================================
    # ACCURACY GRAPH
    # ========================================================

    plt.figure(
        figsize=(10, 5)
    )

    plt.plot(
        accuracy,
        label="Training Accuracy"
    )

    plt.plot(
        val_accuracy,
        label="Validation Accuracy"
    )

    plt.title(
        "Medicinal Plant Model Accuracy"
    )

    plt.xlabel(
        "Epoch"
    )

    plt.ylabel(
        "Accuracy"
    )

    plt.legend()

    plt.grid(True)

    accuracy_path = (
        MODEL_DIR
        / "accuracy.png"
    )

    plt.savefig(
        accuracy_path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close()

    # ========================================================
    # LOSS GRAPH
    # ========================================================

    plt.figure(
        figsize=(10, 5)
    )

    plt.plot(
        loss,
        label="Training Loss"
    )

    plt.plot(
        val_loss,
        label="Validation Loss"
    )

    plt.title(
        "Medicinal Plant Model Loss"
    )

    plt.xlabel(
        "Epoch"
    )

    plt.ylabel(
        "Loss"
    )

    plt.legend()

    plt.grid(True)

    loss_path = (
        MODEL_DIR
        / "loss.png"
    )

    plt.savefig(
        loss_path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close()

    # ========================================================
    # COMPLETE
    # ========================================================

    print(
        "\nTraining completed successfully!"
    )

    print(
        f"Accuracy graph: {accuracy_path}"
    )

    print(
        f"Loss graph: {loss_path}"
    )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()