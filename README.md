# 🌿 Medicinal Plant Identification Using CNN and OpenCV

AI-powered web application for identifying medicinal plants using **CNN/MobileNetV2 and OpenCV**. The system supports image upload and live camera-based prediction with confidence scores and detailed plant information.

## ✨ Features

- 🌿 Medicinal plant identification
- 📷 Image upload & live camera prediction
- 🎯 Confidence-based prediction
- 📚 Scientific name & medicinal uses
- 📄 Downloadable PDF report
- ⚡ Responsive React interface

## 🛠️ Tech Stack

- React.js
- Python
- Django
- Django REST Framework
- TensorFlow / Keras
- CNN / MobileNetV2
- OpenCV
- NumPy
- ReportLab

## 🔄 How It Works

```text
Image Upload / Live Camera
          ↓
    OpenCV Processing
          ↓
   CNN / MobileNetV2
          ↓
   Plant Classification
          ↓
  Confidence Calculation
          ↓
Plant Information & Results
          ↓
      PDF Report
```

## 📸 Plant Identification

Users can upload an image of a medicinal plant or use the live camera to capture a plant image. The image is processed using OpenCV and analyzed by the trained CNN/MobileNetV2 model to identify the plant.

## 📊 Prediction Result

After identification, the application displays:

- Plant name
- Prediction confidence
- Scientific name
- Medicinal uses
- Prediction source

Users can also download the prediction details as a **PDF report**.

## 🏗️ Project Structure

```text
Medicinal-Plant-Identifier/
│
├── backend/
│   ├── ai/
│   ├── api/
│   ├── config/
│   ├── model/
│   ├── preprocessing/
│   ├── services/
│   ├── utils/
│   └── manage.py
│
├── frontend-app/
│   └── src/
│
├── training/
├── test_images/
├── docs/
├── predict.py
└── README.md
```

## 🚀 How to Run

### Backend

Navigate to the backend folder:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install django djangorestframework tensorflow opencv-python numpy reportlab
```

Check the Django project:

```bash
python manage.py check
```

Start the backend server:

```bash
python manage.py runserver
```

Backend:

```text
http://127.0.0.1:8000/
```

### Frontend

Open another terminal and navigate to the frontend:

```bash
cd frontend-app
```

Install dependencies:

```bash
npm install
```

Start the React development server:

```bash
npm run dev
```

Frontend:

```text
http://localhost:5173/
```

## 🎯 Project Goal

The goal of this project is to provide an easy-to-use AI-based solution for identifying medicinal plants through **image upload and live camera input**, while providing useful plant information and prediction results.

## 👨‍💻 Developer

**Hari Haran**

B.Tech – Information Technology

### Tech Stack

**React.js · Django · Django REST Framework · Python · CNN/MobileNetV2 · TensorFlow/Keras · OpenCV**
