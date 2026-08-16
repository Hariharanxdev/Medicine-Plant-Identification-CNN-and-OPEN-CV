# 🌿 Medicinal Plant Identification Using CNN and OpenCV

An AI-powered web application for identifying medicinal plants using **CNN/MobileNetV2 and OpenCV**. The system supports image upload and live camera-based prediction with confidence scores and plant information.

## ✨ Features

 - Medicinal plant identification
 - Image upload & live camera prediction
 - Confidence-based prediction
 - Scientific name & medicinal uses
 - Downloadable PDF report
 - Responsive React interface

## 🛠️ Tech Stack

- React.js
- Python
- Django
- Django REST Framework
- Tensor Flow / Keras
- CNN / MobileNetV2
- OpenCV

## 🔄 How It Works

```text
Image Upload / Live Camera
          ↓
    OpenCV Processing
          ↓
   MobileNetV2 / CNN
          ↓
   Plant Classification
          ↓
 Confidence Calculation
          ↓
Plant Information & Results
          ↓
     PDF Report
📸 Plant Identification

The application allows users to upload a plant image or use their device camera. The image is processed using OpenCV and passed to the trained CNN/MobileNetV2 model for classification.

📊 Prediction Result

The application provides:

Plant name
Prediction confidence
Scientific name
Medicinal uses
Downloadable PDF report
🏗️ Project Structure
Medicinal-Plant-Identifier/
│
├── backend/
│   ├── ai/
│   ├── api/
│   ├── preprocessing/
│   ├── services/
│   └── manage.py
│
├── frontend-app/
│   └── src/
│
├── training/
├── test_images/
├── predict.py
└── README.md

🚀 Running the Project
Backend
cd backend
python -m venv venv

Activate the virtual environment:
