# 🫁 PneumoniaScan AI — Pneumonia Detection from Chest X-Rays

> AI-powered web application that analyzes Chest X-Ray images to detect pneumonia using ResNet50 Transfer Learning, Grad-CAM visualization, and automated PDF report generation.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.20-orange)
![React](https://img.shields.io/badge/React-18-61DAFB)
![Flask](https://img.shields.io/badge/Flask-3.0-black)
![ResNet50](https://img.shields.io/badge/Model-ResNet50-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📸 Screenshots

| Upload & Analyze | Result with Grad-CAM | PDF Report |
|---|---|---|
| Drag & drop X-Ray | Prediction + heatmap | Downloadable report |

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔬 X-Ray Upload | Drag & drop JPG/PNG chest X-rays |
| 🤖 AI Prediction | ResNet50 Transfer Learning — Normal / Pneumonia |
| 📊 Confidence Score | Probability breakdown with animated bars |
| 🌡️ Grad-CAM Heatmap | Highlights lung regions the model focused on |
| 📝 PDF Report | Professional report with image, result & AI summary |
| 🗃️ Scan History | Searchable, paginated records with delete |
| 📈 Dashboard | Stats: total scans, cases, avg confidence, trends |
| 🎯 Optimal Threshold | Auto-tuned threshold from validation set |

---

## 🏗️ Project Structure

```
Pneumonia-Detection-System/
│
├── frontend/                        # React + Vite + Tailwind CSS
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.jsx
│   │   │   ├── ResultCard.jsx       # Prediction result display
│   │   │   ├── ConfidenceBar.jsx    # Animated probability bars
│   │   │   ├── StatCard.jsx         # Dashboard stat widgets
│   │   │   └── ScanRow.jsx          # History table row
│   │   ├── pages/
│   │   │   ├── UploadPage.jsx       # Main scan page
│   │   │   ├── DashboardPage.jsx    # Statistics & charts
│   │   │   ├── HistoryPage.jsx      # Scan history
│   │   │   └── ScanDetailPage.jsx   # Full scan details
│   │   └── utils/api.js             # Axios API calls
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
│
├── backend/                         # Flask REST API
│   ├── app.py                       # Flask app factory
│   ├── extensions.py                # SQLAlchemy instance
│   ├── models.py                    # Database models
│   ├── model/
│   │   ├── train_model.py           # ResNet50 training script (local)
│   │   ├── colab_train.py           # Google Colab training script
│   │   └── predictor.py             # Inference + Grad-CAM
│   ├── routes/
│   |    ├── predict.py              # POST /api/predict
│   |    ├── history.py              # GET/DELETE /api/history
│   |    ├── dashboard.py            # GET /api/dashboard
│   |    └── report.py               # GET /api/report/<id> → PDF
│   |
|   ├── trained_model/               # Saved model files (not in git)
│   |    ├── pneumonia_model.h5      # Main model (ResNet50)
│   |    └── threshold.json          # Optimal classification threshold
|   └── dataset/                     # Kaggle dataset (not in git)
│       └── chest_xray/ 
│           ├── train/NORMAL/
│           ├── train/PNEUMONIA/
│           ├── val/NORMAL/
│           ├── val/PNEUMONIA/
│           ├── test/NORMAL/
│           └── test/PNEUMONIA/
│
│
├── requirements.txt 
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Git

### 1. Create Virtual Environment

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Mac/Linux
 
```

### 2. Train the Model (requires GPU for faster training)

```bash
pip install -r requirements.txt
cd backend
python model/train_model.py
```

### 3. trained Model Files

After training:
```
trained_model/
  ├── pneumonia_model.h5     ← required
  └── threshold.json         ← required (optimal threshold)
```

### 4. Run the Backend

```bash
cd backend
python app.py
# ✅ Running on http://localhost:5000
```

### 5. Run the Frontend

```bash
cd frontend
npm install
npm run dev
# ✅ Running on http://localhost:3000
```

Open **http://localhost:3000** in your browser. 🎉

---

## 🧠 Model Architecture

### Why ResNet50?

EfficientNetB0 was initially tried but produced `val_auc = 0.50` (random guessing) on X-ray data due to ImageNet weight incompatibility. ResNet50 converged properly from epoch 1.

| Component | Detail |
|---|---|
| Base Model | ResNet50 (ImageNet pretrained) |
| Input Size | 224 × 224 × 3 |
| Frozen Layers | All except last 30 |
| Head | GAP → Dense(256) → BN → Dropout(0.5) → Dense(64) → Sigmoid |
| Loss | Binary Crossentropy |
| Optimizer | Adam (lr=1e-4) |
| Class Weights | Balanced (Normal boosted — 3x imbalance) |
| Val Split | 20% of train (Kaggle val set too small — only 16 images) |

### Training Results

| Metric | Score |
|---|---|
| Val AUC | **0.997** |
| Val F1 (macro) | **0.969** |
| Optimal Threshold | **0.65** (tuned on val set) |

### Threshold Tuning

Default sigmoid threshold (0.5) caused Normal misclassification. The optimal threshold is found by maximizing macro-F1 on the validation set and saved to `threshold.json` — loaded automatically by Flask.

---

## 🌡️ Grad-CAM Explained

Grad-CAM (Gradient-weighted Class Activation Mapping) visualizes which regions of the X-ray influenced the model's decision.

**Pneumonia cases:**
- Red/orange hotspot → infected lung region with consolidation/opacity
- Medically meaningful — model focuses on actual pathology

**Normal cases:**
- Diffuse/scattered activation — **this is expected behavior**
- No focal abnormality exists, so model has no specific region to highlight
- Grad-CAM always normalizes to 0–1, so some color always appears

---

## 📄 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/predict` | Upload X-ray, get prediction + Grad-CAM |
| `GET` | `/api/history` | Paginated scan history (`?page=1&search=name`) |
| `GET` | `/api/history/<id>` | Single scan details |
| `DELETE` | `/api/history/<id>` | Delete a scan record |
| `GET` | `/api/dashboard` | Statistics and monthly trend |
| `GET` | `/api/report/<id>` | Download PDF report |
| `GET` | `/api/image/<filename>` | Serve uploaded/Grad-CAM image |

### Predict Request Example

```bash
curl -X POST http://localhost:5000/api/predict \
  -F "image=@chest_xray.jpeg" \
  -F "patient_name=Ahmed Ali" \
  -F "patient_age=35" \
  -F "patient_gender=Male"
```

### Predict Response Example

```json
{
  "scan_id": 1,
  "prediction": "PNEUMONIA",
  "confidence": 97.6,
  "normal_prob": 2.4,
  "pneumonia_prob": 97.6,
  "ai_summary": "High confidence detection of Pneumonia...",
  "scan_date": "13 June 2026, 08:39 PM",
  "has_gradcam": true,
  "image_path": "abc123_xray.jpeg",
  "patient_name": "Ahmed Ali"
}
```

---

## 📦 Tech Stack

### Frontend
| Library | Version | Purpose |
|---|---|---|
| React | 18.3 | UI framework |
| Vite | 5.3 | Build tool |
| Tailwind CSS | 3.4 | Styling |
| Recharts | 2.12 | Dashboard charts |
| React Dropzone | 14.2 | File upload |
| React Hot Toast | 2.4 | Notifications |
| Lucide React | 0.383 | Icons |
| Axios | 1.7 | HTTP client |

### Backend
| Library | Version | Purpose |
|---|---|---|
| Flask | 3.0 | Web framework |
| Flask-SQLAlchemy | 3.1 | ORM |
| Flask-CORS | 4.0 | Cross-origin requests |
| TensorFlow | 2.20 | Deep learning |
| OpenCV | 4.9 | Image processing + Grad-CAM |
| ReportLab | 4.2 | PDF generation |
| scikit-learn | latest | Threshold tuning, metrics |

### Database
- **SQLite** via SQLAlchemy — zero config, file-based

---

## 🗃️ Database Schema

```sql
CREATE TABLE scans (
    id            INTEGER PRIMARY KEY,
    patient_name  TEXT NOT NULL,
    patient_age   INTEGER,
    patient_gender TEXT,
    image_path    TEXT NOT NULL,        -- uploaded filename
    prediction    TEXT NOT NULL,        -- 'NORMAL' | 'PNEUMONIA'
    confidence    REAL NOT NULL,        -- 0.0 – 100.0
    normal_prob   REAL,
    pneumonia_prob REAL,
    gradcam_path  TEXT,                 -- heatmap filename
    ai_summary    TEXT,
    scan_date     DATETIME DEFAULT NOW,
    report_path   TEXT                  -- generated PDF filename
);
```

---

## ⚠️ Known Limitations

- **Normal recall ~55%** at threshold 0.65 — some Normal X-rays may be flagged as Pneumonia. This is intentional (medical AI errs toward sensitivity).
- **Grad-CAM on Normal cases** shows diffuse heatmap — this is expected, not a bug.
- Dataset has **3x more Pneumonia** than Normal — class weights partially compensate.
- Model trained on a single dataset — performance may vary on X-rays from different scanners/hospitals.

---

## ⚠️ Disclaimer

This project is for **educational and portfolio purposes only**.
It is **not a certified medical device** and must **not** be used for actual clinical diagnosis.
Always consult a qualified healthcare professional for medical decisions.

---

### 👨‍💻 Author

- Omair Ali
- Project: Pneumonia Detection from Chest X-Rays

---