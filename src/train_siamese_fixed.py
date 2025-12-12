"""
Proper Siamese CNN for Signature Verification with Contrastive Loss
Generates correct positive (same person) and negative (different people) pairs
"""

import os
os.environ['MPLBACKEND'] = 'Agg'

import numpy as np
from pathlib import Path
import json
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_curve, auc
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, Model
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

print("Loading preprocessed images...")

# Load preprocessed images
base_dir = Path(__file__).parent.parent
data_dir = base_dir / 'data' / 'preprocessed'
metadata_file = base_dir / 'data' / 'csv' / 'signature_metadata.csv'

print(f"Looking for images in: {data_dir}")

images = {}
labels = {}

import cv2

for signer_dir in sorted(data_dir.glob('signer_*')):
    signer_id = signer_dir.name
    images[signer_id] = []
    
    for img_file in sorted(signer_dir.glob('*_processed.png')):
        # Load PNG image
        img = cv2.imread(str(img_file), cv2.IMREAD_GRAYSCALE)
        if img is not None:
            # Normalize to 0-1
            img = img.astype(np.float32) / 255.0
            # Add channel dimension
            img = np.expand_dims(img, axis=-1)
            images[signer_id].append(img)
    
    # All images from same signer get same label
    labels[signer_id] = list(range(len(images[signer_id])))

print(f"Loaded {len(images)} signers")
for signer_id, imgs in images.items():
    print(f"  {signer_id}: {len(imgs)} images")

# Check if we have enough data
total_imgs = sum(len(imgs) for imgs in images.values())
if total_imgs < 10:
    print("⚠️  Warning: Very few images. Model may not train well.")


def create_base_network(input_shape=(128, 128, 1)):
    """Create base CNN network for embedding"""
    model = keras.Sequential([
        # Block 1
        layers.Conv2D(64, (10, 10), activation='relu', input_shape=input_shape, padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        
        # Block 2
        layers.Conv2D(128, (7, 7), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        
        # Block 3
        layers.Conv2D(128, (4, 4), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        
        # Block 4
        layers.Conv2D(256, (4, 4), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Flatten(),
        
        # Dense layers
        layers.Dense(4096, activation='sigmoid'),
        layers.Dense(1024, activation='sigmoid'),
    ])
    return model


def contrastive_loss(y_true, y_pred, margin=1.0):
    """
    Contrastive loss function
    y_true: 1 if same person, 0 if different people
    y_pred: Euclidean distance between embeddings
    """
    # y_true = 1: same person (want distance close to 0)
    # y_true = 0: different person (want distance > margin)
    
    square_pred = tf.square(y_pred)
    square_margin = tf.square(tf.maximum(margin - y_pred, 0))
    return tf.reduce_mean(y_true * square_pred + (1 - y_true) * square_margin)


def euclidean_distance(vects):
    """Compute Euclidean distance between two embedding vectors"""
    x, y = vects
    sum_square = tf.reduce_sum(tf.square(x - y), axis=1, keepdims=True)
    return tf.sqrt(tf.maximum(sum_square, 1e-7))


def create_siamese_model(input_shape=(128, 128, 1)):
    """Create Siamese model"""
    base_network = create_base_network(input_shape)
    
    input_a = keras.Input(shape=input_shape)
    input_b = keras.Input(shape=input_shape)
    
    processed_a = base_network(input_a)
    processed_b = base_network(input_b)
    
    distance = layers.Lambda(euclidean_distance)([processed_a, processed_b])
    
    model = Model(inputs=[input_a, input_b], outputs=distance)
    return model, base_network


def generate_pairs(images_dict, num_pairs_per_signer=20):
    """
    Generate positive and negative pairs
    Positive: images from same signer
    Negative: images from different signers
    """
    # Filter out empty signers
    signer_ids = [s for s in images_dict.keys() if len(images_dict[s]) > 0]
    
    if len(signer_ids) < 2:
        print("⚠️  Warning: Need at least 2 signers with images")
        signer_ids = [s for s in images_dict.keys() if len(images_dict[s]) > 0]
    
    pairs_x1 = []
    pairs_x2 = []
    pairs_y = []
    
    # Generate positive pairs (same person)
    for signer_id in signer_ids:
        imgs = np.array(images_dict[signer_id])
        num_imgs = len(imgs)
        
        if num_imgs < 2:
            continue
            
        # Create some positive pairs from same signer
        num_positives = min(num_pairs_per_signer, num_imgs * (num_imgs - 1) // 2)
        
        for _ in range(num_positives):
            idx1, idx2 = np.random.choice(num_imgs, 2, replace=False)
            pairs_x1.append(imgs[idx1])
            pairs_x2.append(imgs[idx2])
            pairs_y.append(1)  # Same person
    
    # Generate negative pairs (different people)
    if len(signer_ids) >= 2:
        for _ in range(len(pairs_y)):  # Same number of negatives as positives
            signer1, signer2 = np.random.choice(signer_ids, 2, replace=False)
            
            imgs1 = np.array(images_dict[signer1])
            imgs2 = np.array(images_dict[signer2])
            
            idx1 = np.random.randint(0, len(imgs1))
            idx2 = np.random.randint(0, len(imgs2))
            
            pairs_x1.append(imgs1[idx1])
            pairs_x2.append(imgs2[idx2])
            pairs_y.append(0)  # Different person
    else:
        print("⚠️  Warning: Only 1 signer with images, cannot generate negative pairs")
    
    return (np.array(pairs_x1), np.array(pairs_x2), np.array(pairs_y, dtype=np.float32))


print("\nGenerating training and validation pairs...")
X1, X2, y = generate_pairs(images, num_pairs_per_signer=15)

# Split into train and validation
X1_train, X1_val, X2_train, X2_val, y_train, y_val = train_test_split(
    X1, X2, y, test_size=0.2, random_state=42, stratify=y
)

print(f"Training pairs: {len(X1_train)} (positive: {np.sum(y_train)}, negative: {np.sum(1-y_train)})")
print(f"Validation pairs: {len(X1_val)} (positive: {np.sum(y_val)}, negative: {np.sum(1-y_val)})")

print("\nBuilding Siamese model...")
siamese_model, base_network = create_siamese_model()

siamese_model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.0001),
    loss=contrastive_loss,
    metrics=['accuracy']
)

siamese_model.summary()

print("\nTraining model...")
history = siamese_model.fit(
    [X1_train, X2_train], y_train,
    batch_size=16,
    epochs=30,
    validation_data=([X1_val, X2_val], y_val),
    verbose=1,
    callbacks=[
        keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7
        )
    ]
)

print("\nFinding optimal threshold from validation data...")

# Get distances for validation set
val_distances = siamese_model.predict([X1_val, X2_val], verbose=0)

# Calculate ROC curve
fpr, tpr, thresholds = roc_curve(y_val, -val_distances)  # Negate because lower distance = more similar
roc_auc = auc(fpr, tpr)

# Find optimal threshold (Youden's J statistic)
j_scores = tpr - fpr
optimal_idx = np.argmax(j_scores)
optimal_threshold = thresholds[optimal_idx]

print(f"ROC AUC: {roc_auc:.4f}")
print(f"Optimal threshold: {optimal_threshold:.4f}")

# Plot ROC curve
results_dir = base_dir / 'results'
results_dir.mkdir(parents=True, exist_ok=True)

plt.figure(figsize=(8, 6))
plt.plot(fpr, tpr, label=f'ROC curve (AUC = {roc_auc:.3f})')
plt.plot([0, 1], [0, 1], 'k--', label='Random')
plt.axvline(fpr[optimal_idx], color='r', linestyle='--', label=f'Optimal threshold = {optimal_threshold:.3f}')
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate')
plt.title('ROC Curve for Signature Verification')
plt.legend()
plt.grid(True, alpha=0.3)
plt.savefig(str(results_dir / 'roc_curve.png'), dpi=100, bbox_inches='tight')
plt.close()

print("Saved ROC curve to results/roc_curve.png")

# Save models
print("\nSaving models...")
models_dir = base_dir / 'models'
models_dir.mkdir(parents=True, exist_ok=True)

siamese_model.save(str(models_dir / 'siamese_best.h5'))
base_network.save(str(models_dir / 'base_network.h5'))

# Save training history
history_dict = {
    'loss': [float(x) for x in history.history['loss']],
    'accuracy': [float(x) for x in history.history['accuracy']],
    'val_loss': [float(x) for x in history.history['val_loss']],
    'val_accuracy': [float(x) for x in history.history['val_accuracy']],
}
with open(models_dir / 'training_history.json', 'w') as f:
    json.dump(history_dict, f, indent=2)

# Save optimal threshold
threshold_dict = {
    'optimal_threshold': float(optimal_threshold),
    'roc_auc': float(roc_auc),
    'description': 'Distance threshold - distances below this indicate same person'
}
with open(models_dir / 'optimal_threshold.json', 'w') as f:
    json.dump(threshold_dict, f, indent=2)

# Plot training history
results_dir = base_dir / 'results'
results_dir.mkdir(parents=True, exist_ok=True)

fig, axes = plt.subplots(1, 2, figsize=(12, 4))

axes[0].plot(history.history['loss'], label='Train Loss')
axes[0].plot(history.history['val_loss'], label='Validation Loss')
axes[0].set_xlabel('Epoch')
axes[0].set_ylabel('Contrastive Loss')
axes[0].set_title('Model Loss')
axes[0].legend()
axes[0].grid(True, alpha=0.3)

axes[1].plot(history.history['accuracy'], label='Train Accuracy')
axes[1].plot(history.history['val_accuracy'], label='Validation Accuracy')
axes[1].set_xlabel('Epoch')
axes[1].set_ylabel('Accuracy')
axes[1].set_title('Model Accuracy')
axes[1].legend()
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(str(results_dir / 'training_history.png'), dpi=100, bbox_inches='tight')
plt.close()

print("Saved training history to results/training_history.png")

print("\n" + "="*50)
print("✓ Model training complete!")
print("="*50)
print(f"\nModel saved to: models/siamese_best.h5")
print(f"Optimal threshold: {optimal_threshold:.4f}")
print(f"ROC AUC Score: {roc_auc:.4f}")
print(f"\nDistance < {optimal_threshold:.4f} => GENUINE")
print(f"Distance >= {optimal_threshold:.4f} => FORGED")
