# Signature Verification System - Installation & Setup Guide

## 📦 Installation Steps

### Step 1: Environment Setup

#### Windows
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate
```

#### Mac/Linux
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- TensorFlow/Keras for deep learning
- OpenCV for image processing
- FastAPI for backend API
- NumPy, Pandas for data manipulation
- Scikit-learn for metrics
- Matplotlib for visualizations

### Step 3: Data Preparation

1. Create directory structure for raw signatures:
```bash
mkdir -p data/raw/signer_001
mkdir -p data/raw/signer_002
mkdir -p data/raw/signer_003
```

2. Place signature images in respective directories:
```
data/raw/
├── signer_001/
│   ├── signature_01_genuine.png
│   ├── signature_02_genuine.png
│   ├── signature_03_forged.png
│   └── ...
├── signer_002/
│   └── ...
```

**Important**: Filenames should indicate type:
- `genuine` - authentic signatures
- `forged` - fake/forged signatures

### Step 4: Preprocess Images

```bash
cd src
python preprocess.py
cd ..
```

**What happens**:
- Loads raw images from `data/raw/`
- Applies preprocessing (grayscale, blur, thresholding)
- Crops and resizes to 128×128
- Normalizes pixel values
- Saves to `data/preprocessed/`
- Creates `data/csv/signature_metadata.csv`

### Step 5: Train Model

```bash
cd src
python train_siamese.py
cd ..
```

**What happens**:
- Loads preprocessed images
- Generates positive/negative signature pairs
- Builds Siamese CNN architecture
- Trains for 50 epochs with early stopping
- Saves model to `models/siamese_best.h5`
- Saves training history

### Step 6: Evaluate Model

```bash
cd src
python evaluate_model.py
cd ..
```

**What happens**:
- Loads trained model
- Evaluates on test set
- Calculates metrics (accuracy, precision, recall, F1, ROC-AUC, EER)
- Generates visualizations
- Saves results to `results/`

### Step 7: Run Backend Server

```bash
cd src
python app.py
cd ..
```

Server will start at: `http://localhost:8000`

API Documentation available at: `http://localhost:8000/docs`

### Step 8: Run Frontend (Optional)

In a new terminal:

```bash
cd frontend

# Install Node dependencies (first time only)
npm install

# Start development server
npm start
```

Frontend will open at: `http://localhost:3000`

## 🧪 Testing

Run unit tests:

```bash
# All tests
python -m pytest tests/ -v

# Specific test
python -m unittest tests.test_preprocess
```

## 🐳 Docker Setup

### Option 1: Docker Compose (Recommended)

```bash
docker-compose -f docker/docker-compose.yml up
```

### Option 2: Manual Docker

```bash
# Build image
docker build -f docker/Dockerfile -t signature-verifier .

# Run container
docker run -p 8000:8000 -v $(pwd)/data:/app/data signature-verifier
```

## ✅ Verification Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Raw signature images in `data/raw/<signer_id>/`
- [ ] Preprocessing completed (`python src/preprocess.py`)
- [ ] Model trained (`python src/train_siamese.py`)
- [ ] Model evaluated (`python src/evaluate_model.py`)
- [ ] Backend running (`python src/app.py`)
- [ ] Frontend running (optional, `npm start` in frontend/)
- [ ] Can access API at `http://localhost:8000`

## 🔧 Troubleshooting

### Issue: Module not found errors
**Solution**: Ensure virtual environment is activated and dependencies are installed
```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: No images found during preprocessing
**Solution**: Check that images are in the correct directory structure
```bash
ls data/raw/  # Should show signer directories
ls data/raw/signer_001/  # Should show image files
```

### Issue: CUDA/GPU errors
**Solution**: CPU inference works fine, GPU is optional. Ensure TensorFlow is compatible with your GPU driver if using GPU.

### Issue: Port 8000 already in use
**Solution**: Change port in `src/app.py`
```python
uvicorn.run(app, host="0.0.0.0", port=8001)  # Changed from 8000
```

## 📊 Expected Output

### After Preprocessing
```
Starting preprocessing from: .../data/raw
Processing signer: signer_001
  ✓ Processed: signature_01_genuine.png
  ✓ Processed: signature_02_genuine.png
...
Total images processed: 150
Metadata saved to: .../data/csv/signature_metadata.csv
```

### After Training
```
Building Siamese Network...
Model: "siamese_model"
...
Training model...
Epoch 1/50
...
Model saved to: .../models/siamese_best.h5
Training history saved to: .../models/training_history.json
```

### After Evaluation
```
==================================================
EVALUATION METRICS
==================================================
ACCURACY: 0.9250
PRECISION: 0.9100
RECALL: 0.9400
F1_SCORE: 0.9247
ROC_AUC: 0.9680
EQUAL_ERROR_RATE: 0.0850
==================================================
```

## 📞 Next Steps

1. **Improve Model**: Add more training data, adjust hyperparameters
2. **Deploy**: Use Docker/Kubernetes for production deployment
3. **Optimize**: Quantize model for mobile deployment
4. **Extend**: Add batch processing, user authentication
5. **Monitor**: Add logging and performance monitoring

---

For more details, see [README.md](./README.md)
