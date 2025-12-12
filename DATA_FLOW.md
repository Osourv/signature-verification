# Signature Verification System - Data Flow Diagram

## System Architecture & Data Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                     SIGNATURE VERIFICATION SYSTEM                   │
└─────────────────────────────────────────────────────────────────────┘

                            ┌──────────────┐
                            │   Frontend   │
                            │  (React GUI) │
                            └──────┬───────┘
                                   │
                    User uploads two signature images
                                   │
                                   ▼
                    ┌──────────────────────────┐
                    │   File Upload Handler    │
                    │  (Browser → FastAPI)     │
                    └──────────┬───────────────┘
                               │
                               ▼
                    ┌──────────────────────────┐
                    │  Backend FastAPI Server  │
                    │   (src/app.py)           │
                    └──────────┬───────────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
        ▼                      ▼                      ▼
   ┌────────┐           ┌────────────┐        ┌──────────┐
   │  img1  │           │  img2      │        │  Config  │
   └────┬───┘           └─────┬──────┘        └──────────┘
        │                     │
        └─────────┬───────────┘
                  │
                  ▼
        ┌──────────────────────────┐
        │  Image Preprocessing     │
        │  (src/utils.py)          │
        ├──────────────────────────┤
        │ 1. Load image (BGR)      │
        │ 2. Convert to Grayscale  │
        │ 3. Gaussian Blur (5×5)   │
        │ 4. Otsu Thresholding     │
        │ 5. Crop around signature │
        │ 6. Resize to 128×128     │
        │ 7. Normalize (0-1)       │
        └──────────┬───────────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
        ▼                     ▼
   ┌────────┐           ┌────────┐
   │proc_1  │           │proc_2  │
   │128×128 │           │128×128 │
   └────┬───┘           └────┬───┘
        │                    │
        └────────┬───────────┘
                 │
                 ▼
        ┌──────────────────────────┐
        │  Siamese CNN Model       │
        │  (models/siamese_best.h5)│
        ├──────────────────────────┤
        │  Branch A     Branch B    │
        │  (Same weights)           │
        │  Conv2D(32)→BatchNorm     │
        │  →MaxPool                 │
        │  Conv2D(64)→BatchNorm     │
        │  →MaxPool                 │
        │  Conv2D(128)→BatchNorm    │
        │  →MaxPool                 │
        │  Dense(256)→Dropout       │
        │  Dense(128)→Embedding     │
        │                           │
        │  ├─embedding_1 (128-D)    │
        │  └─embedding_2 (128-D)    │
        │                           │
        │  L1 Distance              │
        │  Dense(128)→ReLU          │
        │  Dense(1)→Sigmoid         │
        └──────────┬────────────────┘
                   │
                   ▼
        ┌──────────────────────────┐
        │  Similarity Score        │
        │  (0.0 to 1.0)            │
        │  Example: 0.87           │
        └──────────┬───────────────┘
                   │
                   ▼
        ┌──────────────────────────┐
        │  Threshold Comparison    │
        │  Score >= 0.5 ?          │
        │  (configurable)          │
        └──────────┬───────────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
       YES                    NO
        │                     │
        ▼                     ▼
   ┌──────────┐          ┌──────────┐
   │ GENUINE  │          │ FORGED   │
   │ Decision │          │Decision  │
   └────┬─────┘          └────┬─────┘
        │                     │
        └─────────┬───────────┘
                  │
                  ▼
        ┌──────────────────────────┐
        │  Generate JSON Response  │
        ├──────────────────────────┤
        │ {                        │
        │  "score": 0.87,          │
        │  "decision": "genuine",  │
        │  "threshold": 0.5,       │
        │  "confidence": 0.87      │
        │ }                        │
        └──────────┬───────────────┘
                   │
                   ▼
        ┌──────────────────────────┐
        │   Send to Frontend       │
        │   (FastAPI → Browser)    │
        └──────────┬───────────────┘
                   │
                   ▼
        ┌──────────────────────────┐
        │   Display Results        │
        ├──────────────────────────┤
        │ • Decision (Genuine/Forged)
        │ • Score (0.87)           │
        │ • Confidence (87%)       │
        │ • Progress bar           │
        │ • Detailed explanation   │
        └──────────────────────────┘
```

## Training Data Flow

```
┌─────────────────────────────────────────────┐
│   Raw Signature Images                      │
│   data/raw/<signer_id>/*.png               │
└────────────────┬────────────────────────────┘
                 │
                 ▼
        ┌────────────────────┐
        │ Preprocess Images  │
        │ (src/preprocess.py)│
        └────────────┬───────┘
                     │
        ┌────────────┴────────────┐
        │                         │
        ▼                         ▼
   ┌─────────┐           ┌──────────────┐
   │Processed│           │   Metadata   │
   │ Images  │           │   CSV File   │
   │128×128  │           │  (path,label)│
   └────┬────┘           └──────────────┘
        │
        ▼
┌───────────────────────────┐
│ Generate Training Pairs   │
│ (src/train_siamese.py)    │
├───────────────────────────┤
│ Positive Pairs:           │
│ - Same signer images      │
│ - Label: 1                │
│                           │
│ Negative Pairs:           │
│ - Different signer images │
│ - Label: 0                │
└───────┬───────────────────┘
        │
        ▼
┌───────────────────────────┐
│ Train Siamese Model       │
├───────────────────────────┤
│ Epochs: 50                │
│ Batch Size: 32            │
│ Optimizer: Adam           │
│ Loss: Binary CrossEntropy │
│ Metrics: Accuracy         │
└───────┬───────────────────┘
        │
        ▼
┌───────────────────────────┐
│ Evaluate Model            │
│ (src/evaluate_model.py)   │
├───────────────────────────┤
│ Metrics:                  │
│ • Accuracy                │
│ • Precision               │
│ • Recall                  │
│ • F1-Score                │
│ • ROC-AUC                 │
│ • EER                     │
│                           │
│ Visualizations:           │
│ • ROC Curve               │
│ • Confusion Matrix        │
│ • Embedding Scatter       │
└───────┬───────────────────┘
        │
        ▼
┌───────────────────────────┐
│ Save Results              │
│ models/siamese_best.h5    │
│ results/metrics.json      │
│ results/*.png             │
└───────────────────────────┘
```

## Evaluation Metrics Flow

```
Test Data
├── Pairs: [img1_a, img1_b], [img2_a, img2_b], ...
└── Labels: [1, 0, 1, ...]
    │
    ▼
Model Predictions
├── Scores: [0.92, 0.15, 0.88, ...]
└── Predictions (threshold=0.5): [1, 0, 1, ...]
    │
    ▼
Metrics Calculation
├── Accuracy = (TP + TN) / Total
├── Precision = TP / (TP + FP)
├── Recall = TP / (TP + FN)
├── F1 = 2 * (Precision * Recall) / (Precision + Recall)
├── ROC-AUC = Area Under ROC Curve
└── EER = Equal Error Rate (FPR = FNR)
    │
    ▼
Visualizations
├── Confusion Matrix (4 quadrants: TP, FP, FN, TN)
├── ROC Curve (TPR vs FPR)
└── Embedding Scatter (t-SNE projection)
    │
    ▼
Save Results
└── results/
    ├── metrics.json
    ├── confusion_matrix.png
    ├── roc_curve.png
    └── embedding_scatter.png
```

## API Request/Response Flow

```
Request:
┌──────────────────────────────────────┐
│ POST /verify                         │
├──────────────────────────────────────┤
│ Content-Type: multipart/form-data    │
│ {                                    │
│   file1: <image file>,               │
│   file2: <image file>,               │
│   threshold: 0.5 (optional)          │
│ }                                    │
└──────────────┬───────────────────────┘
               │
               ▼
         FastAPI Handler
            (Preprocess)
               │
               ▼
         Model Inference
               │
               ▼
Response:
┌──────────────────────────────────────┐
│ 200 OK                               │
├──────────────────────────────────────┤
│ {                                    │
│   "score": 0.87,                     │
│   "decision": "genuine",             │
│   "threshold": 0.5,                  │
│   "confidence": 0.87                 │
│ }                                    │
└──────────────────────────────────────┘
```
