# Signature Verification System - Getting Started Guide

## 🎯 Quick Start (5 Minutes)

### 1. Install & Setup (2 min)
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Prepare Sample Data (1 min)
```bash
# Create sample directory structure
mkdir -p data/raw/signer_001
mkdir -p data/raw/signer_002

# Add your signature images to these directories
# (Place PNG/JPG files in data/raw/signer_001/, data/raw/signer_002/, etc.)
```

### 3. Run Pipeline (2 min)
```bash
# Preprocess images
python src/preprocess.py

# Train model (may take 5-10 min depending on data)
python src/train_siamese.py

# Start API server
python src/app.py
```

### 4. Test API
```bash
# In another terminal
curl -X POST http://localhost:8000/verify \
  -F "file1=@signature1.png" \
  -F "file2=@signature2.png"
```

---

## 📊 Project Overview

### What You Get

✅ **Complete CNN-based Signature Verification System**
- Siamese Neural Network for signature matching
- REST API backend (FastAPI)
- React GUI frontend
- Docker support for easy deployment

✅ **Key Features**
- Image preprocessing pipeline
- Model training and evaluation
- Similarity scoring (0.0 to 1.0)
- Confusion matrix, ROC curve, EER metrics
- Batch verification support

✅ **Documentation**
- README.md - Full project documentation
- INSTALLATION.md - Detailed setup guide
- API_DOCUMENTATION.md - API endpoint reference
- DATA_FLOW.md - System architecture diagram

---

## 📁 Project Structure

```
signature-verification/
├── src/                      # Python backend code
│   ├── preprocess.py        # Image preprocessing
│   ├── train_siamese.py     # Model training
│   ├── evaluate_model.py    # Evaluation & metrics
│   ├── app.py              # FastAPI server
│   ├── utils.py            # Helper functions
│   └── config.py           # Configuration
├── frontend/               # React frontend
│   ├── src/
│   │   ├── SignatureVerifier.jsx
│   │   └── SignatureVerifier.css
│   └── package.json
├── models/                # Trained models
├── data/
│   ├── raw/              # Original images
│   ├── preprocessed/     # Processed images
│   └── csv/              # Metadata
├── results/              # Evaluation outputs
├── tests/                # Unit tests
├── docker/               # Docker files
├── requirements.txt      # Python dependencies
├── README.md
├── INSTALLATION.md
└── API_DOCUMENTATION.md
```

---

## 🔄 System Workflow

```
User Interface (React)
        ↓
Upload Two Signatures
        ↓
Backend API (FastAPI)
        ↓
Preprocess Images
├─ Grayscale conversion
├─ Gaussian blur
├─ Otsu thresholding
├─ Crop & resize (128×128)
└─ Normalize
        ↓
Siamese CNN Model
├─ Feature extraction
├─ L1 distance computation
└─ Similarity score
        ↓
Decision Logic
├─ Score ≥ Threshold → GENUINE
└─ Score < Threshold → FORGED
        ↓
Return Results to Frontend
├─ Similarity score
├─ Decision
└─ Confidence level
```

---

## 🚀 Running Each Component

### Preprocessing

```bash
cd src
python preprocess.py
```

**Input**: `data/raw/<signer_id>/<image.png>`
**Output**: 
- `data/preprocessed/<signer_id>/<processed_image.png>`
- `data/csv/signature_metadata.csv`

### Training

```bash
cd src
python train_siamese.py
```

**Input**: `data/csv/signature_metadata.csv`
**Output**: 
- `models/siamese_best.h5`
- `models/base_network.h5`
- `models/training_history.json`

### Evaluation

```bash
cd src
python evaluate_model.py
```

**Output**:
- `results/metrics.json`
- `results/confusion_matrix.png`
- `results/roc_curve.png`
- `results/embedding_scatter.png`

### Backend Server

```bash
cd src
python app.py
```

Starts at `http://localhost:8000`
- API: `http://localhost:8000/verify`
- Docs: `http://localhost:8000/docs`

### Frontend (Optional)

```bash
cd frontend
npm install
npm start
```

Opens at `http://localhost:3000`

---

## 📊 Sample Results

### Signature Verification Result
```json
{
  "score": 0.87,
  "decision": "genuine",
  "threshold": 0.5,
  "confidence": 0.87
}
```

### Model Evaluation Metrics
```
Accuracy:  92.50%
Precision: 91.00%
Recall:    94.00%
F1-Score:  92.47%
ROC-AUC:   96.80%
EER:       8.50%
```

---

## 🎓 Understanding the Model

### Siamese Network
A neural network with two identical branches that process two inputs and compare them.

**Architecture**:
1. Three convolutional blocks (32, 64, 128 filters)
2. Each with batch normalization and max pooling
3. Flatten → Dense(256) → Dropout(0.5)
4. Embedding layer (128-dimensional vector)
5. L1 distance between embeddings
6. Sigmoid for probability output

**Training**:
- Positive pairs: Same person signatures (label = 1)
- Negative pairs: Different person signatures (label = 0)
- Loss: Binary cross-entropy
- Optimizer: Adam

---

## 🔧 Configuration

### Model Hyperparameters (src/config.py)

```python
MODEL_CONFIG = {
    'epochs': 50,
    'batch_size': 32,
    'learning_rate': 0.001,
}
```

### API Settings (src/app.py)

```python
THRESHOLD = 0.5  # Similarity threshold
```

### Preprocessing (src/utils.py)

```python
TARGET_SIZE = 128  # Image size
BLUR_KERNEL = (5, 5)  # Gaussian blur kernel
```

---

## ❓ FAQ

**Q: Do I need GPU?**
A: No, CPU works fine. GPU accelerates training but is optional.

**Q: How many signature images do I need?**
A: Minimum 10-20 per person for decent results. 50+ is better.

**Q: What image formats are supported?**
A: PNG, JPG, JPEG, BMP, TIFF

**Q: Can I change the similarity threshold?**
A: Yes, pass it in the API request: `?threshold=0.7`

**Q: How do I improve accuracy?**
A: Add more diverse signature data, adjust hyperparameters, or retrain.

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| No modules found | Run `pip install -r requirements.txt` |
| No images during preprocessing | Ensure images are in `data/raw/<signer>/` |
| Port 8000 in use | Change port in `app.py` |
| Model not found | Run `train_siamese.py` first |
| Low accuracy | Add more training data |
| Memory error | Reduce batch size or use GPU |

---

## 📞 Next Steps

1. ✅ Setup virtual environment
2. ✅ Install dependencies
3. ✅ Add your signature images
4. ✅ Run preprocessing
5. ✅ Train the model
6. ✅ Start the API server
7. ✅ Test with signatures

---

## 📚 Full Documentation

- **README.md** - Complete project description
- **INSTALLATION.md** - Detailed setup instructions
- **API_DOCUMENTATION.md** - API endpoint reference
- **DATA_FLOW.md** - System architecture & data flow

---

## 🎉 You're Ready!

Your Signature Verification System is now complete and ready to use.

**Start with**: `python src/preprocess.py`

Happy verifying! 🎯
