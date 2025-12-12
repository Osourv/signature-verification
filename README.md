# Signature Verification System using CNN

A complete offline signature verification system using CNN-based Siamese Networks for detecting forged signatures.

## � Quick Start Guide

### Prerequisites
- Python 3.8+ (Python 3.13.5 recommended)
- Node.js 16+ (for React frontend)
- Git

### Installation & Setup

#### 1️⃣ Clone and Setup Backend

```bash
# Navigate to project root
cd signature-verification

# Create and activate Python virtual environment
python -m venv venv
venv\Scripts\activate  # On Windows

# Install Python dependencies
pip install -r requirements.txt
```

#### 2️⃣ Setup Frontend

```bash
cd frontend

# Install Node.js dependencies
npm install
```

### ▶️ Running the Project

#### Terminal 1: Start Backend (Port 8001)
```bash
cd signature-verification\src

# Set environment variables and run
$env:MPLBACKEND='Agg'
$env:TF_CPP_MIN_LOG_LEVEL='3'
python app.py
```

**Expected Output:**
```
[OK] Siamese model loaded successfully
[OK] Base network loaded successfully
[OK] Optimal threshold loaded: 0.5500
Signature Verification API is running
INFO: Uvicorn running on http://0.0.0.0:8001
```

#### Terminal 2: Start Frontend (Port 3000)
```bash
cd signature-verification\frontend

npm start
```

**Expected Output:**
```
Compiled successfully!
Local: http://localhost:3000
```

### 🌐 Access the Application

Open your browser and navigate to:
```
http://localhost:3000
```

## 📖 How to Use

1. **Upload Signatures**: Click the upload boxes to select two signature images (PNG, JPG, BMP)
2. **Adjust Threshold**: 
   - Drag the slider from 0.00 (strict) to 1.00 (lenient)
   - Default: 0.55 (balanced)
3. **Verify**: Click "Verify Signatures" button
4. **View Results**:
   - Decision: Genuine or Forged
   - Similarity: Score 0-1 (higher = more similar)
   - Distance: Euclidean distance between embeddings
   - Confidence: How certain the decision is

## 🏗️ System Architecture

```
Frontend (React)              Backend (FastAPI)
   Port 3000        ←→        Port 8001
   - Upload UI                - Image Preprocessing
   - Threshold Slider         - Siamese CNN Model
   - Results Display          - Distance Computation
   - Canvas Preview           - Decision Logic
```

## 📊 Model Details

- **Architecture**: Siamese CNN with shared weights
- **Loss Function**: Contrastive Loss
- **Distance Metric**: Euclidean Distance
- **Optimal Threshold**: 0.55 (configurable)
- **Input Size**: 128×128 grayscale images
- **Embedding Dimension**: 1024

## 🔧 Configuration

### Change Optimal Threshold

Edit `models/optimal_threshold.json`:
```json
{
  "optimal_threshold": 0.55
}
```

Or adjust dynamically in the UI (0.00 - 1.00)

## ⚠️ Troubleshooting

### Backend won't start
```bash
# Verify models are loaded
curl http://localhost:8001/health

# Check Python version
python --version  # Should be 3.8+

# Reinstall dependencies
pip install --upgrade fastapi uvicorn tensorflow opencv-python
```

### Frontend won't start
```bash
# Clear cache and reinstall
rm -r node_modules package-lock.json
npm install
npm start
```

### CORS Issues
Backend is configured with CORS enabled for localhost:3000 (already set)

## 📁 Project Structure

```
signature-verification/
├── data/
│   ├── raw/                          # Original signature images
│   ├── preprocessed/                 # Processed images (128x128)
│   └── csv/                          # Metadata CSV files
├── src/
│   ├── preprocess.py                 # Image preprocessing module
│   ├── train_siamese.py              # Model training
│   ├── evaluate_model.py             # Model evaluation & visualizations
│   ├── app.py                        # FastAPI backend
│   └── utils.py                      # Utility functions
├── frontend/
│   └── src/
│       ├── SignatureVerifier.jsx     # React component
│       └── SignatureVerifier.css     # Component styles
├── models/
│   ├── siamese_best.h5               # Trained Siamese model
│   ├── base_network.h5               # Base CNN encoder
│   ├── optimal_threshold.json        # Threshold configuration
│   └── training_history.json         # Training metrics
├── README.md                         # Project documentation
└── requirements.txt                  # Python dependencies
```
│   ├── siamese_best.h5               # Trained Siamese model
│   └── base_network.h5               # Feature extraction network
├── results/
│   ├── roc_curve.png                 # ROC curve visualization
│   ├── confusion_matrix.png          # Confusion matrix
│   ├── embedding_scatter.png         # t-SNE scatter plot
│   └── metrics.json                  # Evaluation metrics
├── tests/
│   ├── test_preprocess.py            # Preprocessing tests
│   ├── test_model.py                 # Model tests
│   └── test_api.py                   # API tests
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── requirements.txt                   # Python dependencies
├── .gitignore                        # Git ignore file
└── README.md                          # This file
```

## 📤 Upload to GitHub

### Step 1: Create GitHub Repository

1. Go to [github.com](https://github.com)
2. Click **"New repository"** button
3. Enter repository name: `signature-verification`
4. Add description: `CNN-based Signature Verification System using Siamese Networks`
5. Choose **Public** (or Private)
6. **DO NOT** initialize with README, .gitignore, or license (you already have these)
7. Click **"Create repository"**

### Step 2: Initialize Git Locally

```bash
cd "c:\Users\Ankit\Downloads\data mining project\signature-verification"

# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Signature Verification System with Siamese CNN"
```

### Step 3: Add Remote & Push to GitHub

```bash
# Replace YOUR_USERNAME and YOUR_REPO with your actual GitHub username and repo name
git remote add origin https://github.com/YOUR_USERNAME/signature-verification.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

**Example:**
```bash
git remote add origin https://github.com/ankit123/signature-verification.git
git branch -M main
git push -u origin main
```

### Step 4: Verify Upload

1. Go to your repository URL: `https://github.com/YOUR_USERNAME/signature-verification`
2. Verify all files are uploaded
3. Check that README displays correctly

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 14+ (for frontend)
- Git

### 1. Clone and Setup

```bash
# Navigate to project directory
cd signature-verification

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Prepare Data

1. Create directories for your signature images:
```bash
mkdir -p data/raw/signer_01
mkdir -p data/raw/signer_02
# ... continue for more signers
```

2. Place signature images in the directories:
```
data/raw/
├── signer_01/
│   ├── signature_01_genuine.png
│   ├── signature_02_genuine.png
│   └── ...
├── signer_02/
│   ├── signature_01_genuine.png
│   └── ...
```

**Note**: Filenames should contain "genuine" for authentic signatures or "forged" for forged ones.

### 3. Preprocess Images

```bash
cd src
python preprocess.py
```

This will:
- Load raw signature images
- Apply grayscale conversion, Gaussian blur, and Otsu thresholding
- Crop and resize signatures to 128×128
- Normalize pixel values
- Save preprocessed images to `data/preprocessed/`
- Generate `data/csv/signature_metadata.csv` with metadata

### 4. Train the Model

```bash
python train_siamese.py
```

This will:
- Build a Siamese CNN architecture
- Generate positive and negative signature pairs
- Train for 50 epochs with early stopping
- Save model to `models/siamese_best.h5`
- Save training history to `models/training_history.json`

### 5. Evaluate the Model

```bash
python evaluate_model.py
```

This will:
- Compute embeddings for test images
- Calculate accuracy, precision, recall, F1-score, ROC-AUC, EER
- Generate visualizations (ROC curve, confusion matrix, embedding scatter)
- Save results to `results/`

### 6. Run the Backend

```bash
python app.py
```

The FastAPI server will start at `http://localhost:8000`

### 7. Run the Frontend

In a new terminal:

```bash
cd frontend

# Install dependencies (if not done)
npm install

# Start development server
npm start
```

The frontend will open at `http://localhost:3000`

## 📊 Model Architecture

### Siamese Network

```
Input Image (128×128×1)
    ↓
[Conv2D(32, 3×3) → BatchNorm → MaxPool(2×2)]
    ↓
[Conv2D(64, 3×3) → BatchNorm → MaxPool(2×2)]
    ↓
[Conv2D(128, 3×3) → BatchNorm → MaxPool(2×2)]
    ↓
Flatten → Dense(256) → Dropout(0.5) → Dense(128, sigmoid)
    ↓
Embedding (128-D vector)
```

**Training**:
- Two identical copies process different images
- L1 distance between embeddings
- Sigmoid output for binary classification (0 = different, 1 = same)
- Loss: Binary Cross-Entropy

## 📈 API Endpoints

### `/verify` (POST)
Verify two signature images

**Request**:
```bash
curl -X POST "http://localhost:8000/verify" \
  -F "file1=@signature1.png" \
  -F "file2=@signature2.png" \
  -F "threshold=0.5"
```

**Response**:
```json
{
  "score": 0.87,
  "decision": "genuine",
  "threshold": 0.5,
  "confidence": 0.87
}
```

### `/verify-batch` (POST)
Verify multiple signature pairs

### `/health` (GET)
Health check endpoint

### `/info` (GET)
Get model information

## 🧪 Testing

Run unit tests:

```bash
python -m pytest tests/
```

Or individually:

```bash
python -m unittest tests.test_preprocess
python -m unittest tests.test_model
python -m unittest tests.test_api
```

## 🐳 Docker Deployment

Build and run with Docker:

```bash
# Build image
docker build -f docker/Dockerfile -t signature-verifier .

# Run container
docker run -p 8000:8000 -v $(pwd)/data:/app/data signature-verifier
```

Or with docker-compose:

```bash
docker-compose -f docker/docker-compose.yml up
```

## 📊 Sample Results

### Evaluation Metrics Example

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
THRESHOLD: 0.5000
==================================================
```

### Visualizations Generated

1. **ROC Curve**: Shows model's true positive rate vs false positive rate
2. **Confusion Matrix**: Shows correct/incorrect predictions for each class
3. **Embedding Scatter**: t-SNE visualization of signature embeddings

## 🔧 Configuration

Adjust these parameters in the code:

### In `train_siamese.py`:
- `epochs`: Number of training epochs (default: 50)
- `batch_size`: Batch size for training (default: 32)
- `learning_rate`: Learning rate for optimizer (default: 0.001)

### In `app.py`:
- `THRESHOLD`: Default similarity threshold (default: 0.5)

### In `evaluate_model.py`:
- Threshold for classification decisions
- Visualization options

## 📝 Data Format

### Signature Metadata CSV

```csv
path,filename,signer_id,label,original_file
/path/to/sig.png,sig_processed.png,signer_01,0,signature_01_genuine.png
...
```

- **label**: 0 = genuine, 1 = forged
- **path**: Full path to preprocessed image
- **signer_id**: Unique identifier for person

## 🎓 Learning Outcomes

This project demonstrates:

- **Deep Learning**: CNN architecture and Siamese Networks
- **Image Processing**: Preprocessing pipelines (thresholding, cropping, normalization)
- **Model Training**: Pair generation, loss functions, evaluation metrics
- **Web Development**: FastAPI backend, React frontend
- **Data Science**: Metrics calculation, ROC-AUC, EER, visualizations
- **Containerization**: Docker deployment

## 🚨 Troubleshooting

### No images found during preprocessing
- Ensure images are in `data/raw/<signer_id>/` directories
- Check file format (.png, .jpg, .jpeg, .bmp)

### Model not loading during API startup
- Verify model exists at `models/siamese_best.h5`
- Run `train_siamese.py` to generate trained model

### CORS errors in frontend
- Backend CORS middleware is configured in `app.py`
- Check if backend is running on `http://localhost:8000`

### Low accuracy after training
- Use more diverse signature samples
- Adjust preprocessing parameters
- Increase training epochs
- Tune learning rate

## 📚 References

- [Siamese Networks](https://www.cs.cmu.edu/~rsalakhu/papers/oneshot1.pdf)
- [TensorFlow Documentation](https://www.tensorflow.org/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [OpenCV Image Processing](https://docs.opencv.org/)

## 👥 Team

College Group Project - Signature Verification System

## 📄 License

This project is created for educational purposes.

## 📧 Contact & Support

For questions or issues, please refer to the project documentation or contact the project team.

---

**Happy Signature Verifying! 🎯**
