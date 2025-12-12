# Signature Verification System - Model Architecture Documentation

## 📐 Siamese CNN Architecture

### Overview
The Siamese Convolutional Neural Network consists of two identical branches that process images in parallel and compute their similarity using L1 distance.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    INPUT LAYER (128×128×1)                         │
│                    ↓                     ↓                          │
│                  IMAGE 1              IMAGE 2                      │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────────────┬────────────────────────────────────┬──────────────────┐
│   BRANCH A           │        (Shared Weights)           │    BRANCH B      │
└──────────────────────┴────────────────────────────────────┴──────────────────┘

┌──────────────────────────────────────────────────────────────────────────┐
│ CONVOLUTIONAL BLOCK 1                                                    │
├──────────────────────────────────────────────────────────────────────────┤
│ Conv2D(filters=32, kernel_size=(3,3), padding='same')                  │
│         ↓                                                                │
│ BatchNormalization()                                                     │
│         ↓                                                                │
│ ReLU Activation                                                          │
│         ↓                                                                │
│ MaxPooling2D(pool_size=(2,2))                                           │
│         ↓                                                                │
│ Output Shape: (64, 64, 32)                                             │
└──────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────┐
│ CONVOLUTIONAL BLOCK 2                                                    │
├──────────────────────────────────────────────────────────────────────────┤
│ Conv2D(filters=64, kernel_size=(3,3), padding='same')                  │
│         ↓                                                                │
│ BatchNormalization()                                                     │
│         ↓                                                                │
│ ReLU Activation                                                          │
│         ↓                                                                │
│ MaxPooling2D(pool_size=(2,2))                                           │
│         ↓                                                                │
│ Output Shape: (32, 32, 64)                                             │
└──────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────┐
│ CONVOLUTIONAL BLOCK 3                                                    │
├──────────────────────────────────────────────────────────────────────────┤
│ Conv2D(filters=128, kernel_size=(3,3), padding='same')                 │
│         ↓                                                                │
│ BatchNormalization()                                                     │
│         ↓                                                                │
│ ReLU Activation                                                          │
│         ↓                                                                │
│ MaxPooling2D(pool_size=(2,2))                                           │
│         ↓                                                                │
│ Output Shape: (16, 16, 128)                                            │
└──────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────┐
│ FLATTEN LAYER                                                            │
├──────────────────────────────────────────────────────────────────────────┤
│ Flatten()                                                                │
│         ↓                                                                │
│ Output Shape: (32768,)                                                 │
└──────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────┐
│ DENSE LAYER 1                                                            │
├──────────────────────────────────────────────────────────────────────────┤
│ Dense(units=256)                                                        │
│         ↓                                                                │
│ ReLU Activation                                                          │
│         ↓                                                                │
│ Dropout(rate=0.5)                                                       │
│         ↓                                                                │
│ Output Shape: (256,)                                                   │
└──────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────┐
│ EMBEDDING LAYER (SHARED REPRESENTATION)                                  │
├──────────────────────────────────────────────────────────────────────────┤
│ Dense(units=128, activation='sigmoid')                                  │
│         ↓                                                                │
│ Output Shape: (128,)                                                   │
│                                                                          │
│ Embedding Vector: 128-dimensional feature representation                │
└──────────────────────────────────────────────────────────────────────────┘

                    EMBEDDING_1                EMBEDDING_2
                         ↓                             ↓

┌──────────────────────────────────────────────────────────────────────────┐
│ L1 DISTANCE LAYER                                                        │
├──────────────────────────────────────────────────────────────────────────┤
│ L1Distance = |Embedding_1 - Embedding_2|                               │
│         ↓                                                                │
│ Output Shape: (128,)                                                   │
└──────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────┐
│ SIMILARITY LAYERS                                                        │
├──────────────────────────────────────────────────────────────────────────┤
│ Dense(units=128, activation='relu')                                     │
│         ↓                                                                │
│ Dense(units=1, activation='sigmoid')                                    │
│         ↓                                                                │
│ Output Shape: (1,)                                                     │
│ Output Range: [0.0, 1.0]                                               │
│                                                                          │
│ Interpretation:                                                          │
│ - 1.0 = Maximum similarity (same person)                                │
│ - 0.0 = No similarity (different person)                                │
└──────────────────────────────────────────────────────────────────────────┘
```

### Layer-by-Layer Details

| Layer | Type | Parameters | Output Shape |
|-------|------|-----------|--------------|
| Input | - | - | (128, 128, 1) |
| Conv2D | 32 filters, 3×3 kernel | 928 | (128, 128, 32) |
| BatchNorm | - | 128 | (128, 128, 32) |
| MaxPool | 2×2 pool | - | (64, 64, 32) |
| Conv2D | 64 filters, 3×3 kernel | 18,496 | (64, 64, 64) |
| BatchNorm | - | 256 | (64, 64, 64) |
| MaxPool | 2×2 pool | - | (32, 32, 64) |
| Conv2D | 128 filters, 3×3 kernel | 73,856 | (32, 32, 128) |
| BatchNorm | - | 512 | (32, 32, 128) |
| MaxPool | 2×2 pool | - | (16, 16, 128) |
| Flatten | - | - | (32,768) |
| Dense | 256 units | 8,388,864 | (256) |
| Dropout | 0.5 rate | - | (256) |
| Dense (Embedding) | 128 units | 32,896 | (128) |
| L1Distance | - | - | (128) |
| Dense | 128 units | 16,512 | (128) |
| Dense (Output) | 1 unit | 129 | (1) |

### Total Parameters: ~8.5 Million

---

## 🧠 How It Works

### Siamese Network Concept

The Siamese network uses **weight sharing** to compare two inputs:

1. **Feature Extraction**: Both images are processed through identical CNN branches
2. **Embedding**: Creates a 128-dimensional vector representation
3. **Comparison**: Computes L1 distance between embeddings
4. **Scoring**: Outputs a similarity score (0-1)

### Training Process

```python
# Positive Pair (Same Person)
image1 = signature_from_person_A
image2 = signature_from_person_A
label = 1  # Should output ~1.0

# Negative Pair (Different Person)
image1 = signature_from_person_A
image2 = signature_from_person_B
label = 0  # Should output ~0.0
```

### Loss Function: Binary Cross-Entropy

```
BCE Loss = -[y * log(y_pred) + (1-y) * log(1-y_pred)]

Where:
y = true label (1 for same, 0 for different)
y_pred = predicted probability (0-1)
```

---

## 📊 Training Hyperparameters

```python
EPOCHS = 50
BATCH_SIZE = 32
LEARNING_RATE = 0.001
VALIDATION_SPLIT = 0.2
DROPOUT_RATE = 0.5
```

### Optimization Strategy

- **Optimizer**: Adam (Adaptive Moment Estimation)
- **Learning Rate Reduction**: Reduce LR if validation loss plateaus
- **Early Stopping**: Stop if validation loss doesn't improve for 10 epochs

---

## 🔍 Embedding Space

### What is an Embedding?

The 128-dimensional embedding is a compact representation of the signature's features:

- **Geometric Interpretation**: Points in 128D space
- **Signatures from same person**: Located close to each other
- **Signatures from different people**: Located far apart

### t-SNE Visualization

```
In 2D (after t-SNE dimensionality reduction):

    Person A signatures (Genuine):  ●●●
    Person B signatures (Genuine):  ■■■
    Person C signatures (Genuine):  ▲▲▲
    
    Forged signatures:  ✕ (scattered)
    
The embedding space naturally separates genuine from forged signatures.
```

---

## 📈 Model Performance

### Expected Metrics on Test Set

```
Accuracy:     92-95%
Precision:    90-94%
Recall:       92-96%
F1-Score:     91-95%
ROC-AUC:      96-98%
EER (Equal Error Rate): 5-10%
```

### Factors Affecting Performance

- **Data Quality**: Clear, consistent signatures
- **Data Quantity**: 50+ samples per person
- **Preprocessing**: Proper grayscale conversion and thresholding
- **Training Duration**: More epochs = better (with early stopping)

---

## 🚀 Inference Pipeline

```python
# During API request:

1. Load image 1 & 2
2. Preprocess (128×128 resize, normalize)
3. Extract embedding from branch 1
4. Extract embedding from branch 2
5. Compute L1 distance
6. Pass through similarity layers
7. Output score (0-1)
8. Compare with threshold
9. Return decision (genuine/forged)
```

---

## 💾 Model Files

- **siamese_best.h5**: Complete Siamese model (includes both branches)
- **base_network.h5**: Just the feature extraction branch (for computing embeddings)

### Model Size

- Siamese Model: ~34MB (HDF5 format)
- Can be reduced to ~8MB with quantization

---

## 🎯 Design Decisions

1. **Why Siamese Network?**
   - Efficiently compares two images
   - Uses weight sharing (fewer parameters)
   - Better for one-shot learning

2. **Why 128D Embedding?**
   - Balances dimensionality vs. expressiveness
   - Reasonable computation cost
   - Good generalization

3. **Why BatchNormalization?**
   - Stabilizes training
   - Allows higher learning rates
   - Reduces overfitting

4. **Why L1 Distance?**
   - Computationally efficient
   - Works well with sigmoid output
   - Interpretable as "distance"

---

For more information, see [README.md](./README.md)
