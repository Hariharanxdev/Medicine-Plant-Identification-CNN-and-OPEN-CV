from api.predictor import predict_plant
from ai.medicinal_info import get_medicinal_info


def process_prediction(
    image_path,
    source="upload"
):

    # ======================================================
    # MODEL PREDICTION
    # ======================================================

    prediction = predict_plant(
        image_path,
        source=source
    )

    # ======================================================
    # No plant detected / low confidence
    # ======================================================

    if not prediction.get("plant"):

        return {
            "plant": None,
            "confidence": prediction.get(
                "confidence",
                0
            ),
            "detected": prediction.get(
                "detected",
                False
            ),
            "message": prediction.get(
                "message",
                "Plant could not be identified."
            ),
            "scientific_name":
                "Information unavailable",
            "uses":
                "Information unavailable"
        }

    # ======================================================
    # Plant name
    # ======================================================

    plant_name = prediction["plant"]

    # ======================================================
    # Get medicinal information
    # ======================================================

    try:

        medicinal_info = get_medicinal_info(
            plant_name
        )

    except Exception as error:

        print(
            "Medicinal information error:",
            error
        )

        medicinal_info = {}

    # ======================================================
    # Safely extract information
    # ======================================================

    scientific_name = medicinal_info.get(
        "scientific_name",
        "Information unavailable"
    )

    uses = medicinal_info.get(
        "uses",
        "Information unavailable"
    )

    # ======================================================
    # Return COMPLETE result
    # ======================================================

    return {
        "plant": plant_name,

        "confidence": prediction.get(
            "confidence",
            0
        ),

        "detected": prediction.get(
            "detected",
            True
        ),

        "scientific_name":
            scientific_name,

        "uses":
            uses
    }