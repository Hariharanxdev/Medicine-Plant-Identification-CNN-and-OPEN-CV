import os
import uuid
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from django.conf import settings
from django.http import FileResponse

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image as ReportLabImage,
    Table,
    TableStyle,
)

from .serializers import ImageUploadSerializer
from services.prediction_service import process_prediction


# ==========================================================
# HOME API
# ==========================================================

class HomeAPIView(APIView):

    def get(self, request):

        return Response(
            {
                "message": "Medicinal Plant Identification API",
                "version": "1.0.0",
                "status": "Running",
            }
        )


# ==========================================================
# PREDICTION API
# ==========================================================

class PredictAPIView(APIView):

    def post(self, request):

        # ==================================================
        # Validate uploaded image
        # ==================================================

        serializer = ImageUploadSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        image = serializer.validated_data["image"]

        # ==================================================
        # Get prediction source
        # ==================================================

        source = request.data.get(
            "source",
            "upload"
        )

        if source not in [
            "upload",
            "camera"
        ]:

            source = "upload"

        # ==================================================
        # Upload folder
        # ==================================================

        upload_folder = os.path.join(
            settings.MEDIA_ROOT,
            "uploads"
        )

        os.makedirs(
            upload_folder,
            exist_ok=True
        )

        # ==================================================
        # Create unique filename
        # ==================================================

        extension = os.path.splitext(
            image.name
        )[1]

        if not extension:
            extension = ".jpg"

        filename = (
            f"{uuid.uuid4().hex}"
            f"{extension}"
        )

        file_path = os.path.join(
            upload_folder,
            filename
        )

        # ==================================================
        # Save image
        # ==================================================

        try:

            with open(
                file_path,
                "wb+"
            ) as destination:

                for chunk in image.chunks():

                    destination.write(
                        chunk
                    )

            # ==================================================
            # Prediction
            # ==================================================

            result = process_prediction(
                file_path,
                source=source
            )

            # ==================================================
            # Response
            # ==================================================

            return Response(
                {
                    "success": True,
                    "message": "Prediction successful",
                    "source": source,
                    "filename": filename,
                    "result": result,
                },
                status=status.HTTP_200_OK
            )

        except Exception as error:

            print(
                "Prediction error:",
                error
            )

            return Response(
                {
                    "success": False,
                    "message": "Prediction failed",
                    "error": str(error),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# ==========================================================
# PDF REPORT API
# ==========================================================

class ReportAPIView(APIView):

    def post(self, request):

        # ==================================================
        # Validate uploaded image
        # ==================================================

        serializer = ImageUploadSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        image = serializer.validated_data["image"]

        # ==================================================
        # Get prediction source
        # ==================================================

        source = request.data.get(
            "source",
            "upload"
        )

        if source not in [
            "upload",
            "camera"
        ]:

            source = "upload"

        # ==================================================
        # Upload folder
        # ==================================================

        upload_folder = os.path.join(
            settings.MEDIA_ROOT,
            "uploads"
        )

        os.makedirs(
            upload_folder,
            exist_ok=True
        )

        # ==================================================
        # Create unique filename
        # ==================================================

        extension = os.path.splitext(
            image.name
        )[1]

        if not extension:
            extension = ".jpg"

        filename = (
            f"{uuid.uuid4().hex}"
            f"{extension}"
        )

        file_path = os.path.join(
            upload_folder,
            filename
        )

        try:

            # ==================================================
            # Save uploaded image
            # ==================================================

            with open(
                file_path,
                "wb+"
            ) as destination:

                for chunk in image.chunks():

                    destination.write(
                        chunk
                    )

            # ==================================================
            # Run prediction
            # ==================================================

            result = process_prediction(
                file_path,
                source=source
            )

            # ==================================================
            # Check prediction
            # ==================================================

            if not result.get("plant"):

                return Response(
                    {
                        "success": False,
                        "message": (
                            "Plant could not be identified."
                        ),
                        "result": result,
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            # ==================================================
            # Get prediction information
            # ==================================================

            plant_name = result.get(
                "plant",
                "Information unavailable"
            )

            confidence = result.get(
                "confidence",
                0
            )

            scientific_name = result.get(
                "scientific_name",
                "Information unavailable"
            )

            uses = result.get(
                "uses",
                "Information unavailable"
            )

            # ==================================================
            # Create PDF-safe medicinal uses
            # ==================================================

            if isinstance(uses, list):

                uses_lines = []

                for use in uses:

                    safe_use = escape(
                        str(use)
                    )

                    uses_lines.append(
                        f"• {safe_use}"
                    )

                uses_text = "<br/>".join(
                    uses_lines
                )

            else:

                safe_uses = escape(
                    str(uses)
                )

                # Convert common separators
                # into PDF line breaks
                safe_uses = (
                    safe_uses
                    .replace(
                        ", ",
                        "<br/>• "
                    )
                )

                uses_text = (
                    f"• {safe_uses}"
                )

            # ==================================================
            # Escape other text
            # ==================================================

            safe_plant_name = escape(
                str(plant_name)
            )

            safe_scientific_name = escape(
                str(scientific_name)
            )

            safe_source = escape(
                source.capitalize()
            )

            # ==================================================
            # Create PDF in memory
            # ==================================================

            pdf_buffer = BytesIO()

            document = SimpleDocTemplate(
                pdf_buffer,
                pagesize=A4,

                rightMargin=40,
                leftMargin=40,
                topMargin=40,
                bottomMargin=40,
            )

            # ==================================================
            # PDF styles
            # ==================================================

            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                "ReportTitle",
                parent=styles["Title"],
                fontName="Helvetica-Bold",
                fontSize=20,
                leading=24,
                alignment=TA_CENTER,
                spaceAfter=10,
            )

            heading_style = ParagraphStyle(
                "ReportHeading",
                parent=styles["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=15,
                leading=18,
                spaceAfter=10,
            )

            label_style = ParagraphStyle(
                "TableLabel",
                parent=styles["BodyText"],
                fontName="Helvetica-Bold",
                fontSize=10,
                leading=13,
            )

            value_style = ParagraphStyle(
                "TableValue",
                parent=styles["BodyText"],
                fontName="Helvetica",
                fontSize=10,
                leading=14,
                wordWrap="CJK",
            )

            # ==================================================
            # PDF story
            # ==================================================

            story = []

            # ==================================================
            # Title
            # ==================================================

            story.append(
                Paragraph(
                    "Medicinal Plant Identification Report",
                    title_style
                )
            )

            story.append(
                Spacer(
                    1,
                    15
                )
            )

            # ==================================================
            # Plant image
            # ==================================================

            try:

                plant_image = ReportLabImage(
                    file_path,
                    width=4.5 * inch,
                    height=3.5 * inch,
                )

                plant_image.hAlign = "CENTER"

                story.append(
                    plant_image
                )

                story.append(
                    Spacer(
                        1,
                        20
                    )
                )

            except Exception as image_error:

                print(
                    "PDF image error:",
                    image_error
                )

            # ==================================================
            # Prediction heading
            # ==================================================

            story.append(
                Paragraph(
                    "Prediction Details",
                    heading_style
                )
            )

            story.append(
                Spacer(
                    1,
                    8
                )
            )

            # ==================================================
            # Prediction table
            #
            # IMPORTANT:
            # Every cell containing text is a Paragraph.
            # This allows ReportLab to wrap long text.
            # ==================================================

            prediction_data = [

                [
                    Paragraph(
                        "Plant Name",
                        label_style
                    ),
                    Paragraph(
                        safe_plant_name,
                        value_style
                    ),
                ],

                [
                    Paragraph(
                        "Confidence",
                        label_style
                    ),
                    Paragraph(
                        f"{confidence}%",
                        value_style
                    ),
                ],

                [
                    Paragraph(
                        "Scientific Name",
                        label_style
                    ),
                    Paragraph(
                        safe_scientific_name,
                        value_style
                    ),
                ],

                [
                    Paragraph(
                        "Medicinal Uses",
                        label_style
                    ),
                    Paragraph(
                        uses_text,
                        value_style
                    ),
                ],

                [
                    Paragraph(
                        "Prediction Source",
                        label_style
                    ),
                    Paragraph(
                        safe_source,
                        value_style
                    ),
                ],

                [
                    Paragraph(
                        "Date & Time",
                        label_style
                    ),
                    Paragraph(
                        datetime.now().strftime(
                            "%d-%m-%Y %H:%M:%S"
                        ),
                        value_style
                    ),
                ],
            ]

            # ==================================================
            # Create table
            # ==================================================

            table = Table(
                prediction_data,

                colWidths=[
                    1.6 * inch,
                    4.9 * inch,
                ],

                repeatRows=0,
            )

            # ==================================================
            # Table style
            # ==================================================

            table.setStyle(
                TableStyle(
                    [

                        # --------------------------------------
                        # Label background
                        # --------------------------------------

                        (
                            "BACKGROUND",
                            (0, 0),
                            (0, -1),
                            colors.HexColor(
                                "#EAF7EF"
                            ),
                        ),

                        # --------------------------------------
                        # Grid
                        # --------------------------------------

                        (
                            "GRID",
                            (0, 0),
                            (-1, -1),
                            0.5,
                            colors.grey,
                        ),

                        # --------------------------------------
                        # Vertical alignment
                        # --------------------------------------

                        (
                            "VALIGN",
                            (0, 0),
                            (-1, -1),
                            "TOP",
                        ),

                        # --------------------------------------
                        # Padding
                        # --------------------------------------

                        (
                            "TOPPADDING",
                            (0, 0),
                            (-1, -1),
                            7,
                        ),

                        (
                            "BOTTOMPADDING",
                            (0, 0),
                            (-1, -1),
                            7,
                        ),

                        (
                            "LEFTPADDING",
                            (0, 0),
                            (-1, -1),
                            8,
                        ),

                        (
                            "RIGHTPADDING",
                            (0, 0),
                            (-1, -1),
                            8,
                        ),
                    ]
                )
            )

            story.append(
                table
            )

            story.append(
                Spacer(
                    1,
                    25
                )
            )

            # ==================================================
            # Footer
            # ==================================================

            story.append(
                Paragraph(
                    "Generated by Medicinal Plant Identifier",
                    styles["BodyText"]
                )
            )

            # ==================================================
            # Generate PDF
            # ==================================================

            document.build(
                story
            )

            pdf_buffer.seek(0)

            # ==================================================
            # Return PDF
            # ==================================================

            return FileResponse(
                pdf_buffer,
                as_attachment=True,
                filename=(
                    f"{plant_name}_"
                    "medicinal_plant_report.pdf"
                ),
                content_type="application/pdf",
            )

        except Exception as error:

            print(
                "PDF report error:",
                error
            )

            return Response(
                {
                    "success": False,
                    "message": (
                        "Unable to generate PDF report."
                    ),
                    "error": str(error),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )