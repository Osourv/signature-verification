"""Quick training script with synthetic data for demo"""
import numpy as np
import os
import json
from pathlib import Path
from tensorflow import keras
from tensorflow.keras import layers
import cv2

# Create models directory if needed
os.makedirs('../models', exist_ok=True)
os.makedirs('../results', exist_ok=True)

print("Creating synthetic signature data for training...")

# Generate synthetic pairs
np.random.seed(42)
n_samples = 100

X1 = np.random.randn(n_samples, 128, 128, 1).astype('float32')
X2 = np.random.randn(n_samples, 128, 128, 1).astype('float32')

# Create labels: 50% genuine (same person, similar), 50% forged (different)
y = np.array([1]*50 + [0]*50)

# Make genuine pairs more similar
X2[:50] = X1[:50] + np.random.randn(50, 128, 128, 1) * 0.1

# Normalize
X1 = np.clip(X1, -1, 1)
X2 = np.clip(X2, -1, 1)

print(f"Training data shape: X1={X1.shape}, X2={X2.shape}, y={y.shape}")

# Build Siamese model
def create_base_network():
    model = keras.Sequential([
        layers.Conv2D(32, (3, 3), activation='relu', input_shape=(128, 128, 1)),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        
        layers.Conv2D(64, (3, 3), activation='relu'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        
        layers.Conv2D(128, (3, 3), activation='relu'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        
        layers.Flatten(),
        layers.Dense(128, activation='relu'),
    ])
    return model

base_network = create_base_network()

# Create Siamese network
input1 = keras.Input(shape=(128, 128, 1))
input2 = keras.Input(shape=(128, 128, 1))

embed1 = base_network(input1)
embed2 = base_network(input2)

# L1 distance
distance = layers.Lambda(
    lambda x: keras.backend.abs(x[0] - x[1])
)([embed1, embed2])

output = layers.Dense(1, activation='sigmoid')(distance)

siamese_model = keras.Model(inputs=[input1, input2], outputs=output)
siamese_model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=1e-4),
    loss='binary_crossentropy',
    metrics=['accuracy']
)

print("Training model...")
history = siamese_model.fit(
    [X1, X2], y,
    epochs=10,
    batch_size=16,
    validation_split=0.2,
    verbose=1
)

# Save model
model_path = 'models/siamese_best.h5'
siamese_model.save(model_path)
print(f"✓ Model saved to {model_path}")

# Save base network
base_model_path = 'models/base_network.h5'
base_network.save(base_model_path)
print(f"✓ Base network saved to {base_model_path}")

# Save training history
history_path = 'models/training_history.json'
history_dict = {
    'loss': [float(x) for x in history.history['loss']],
    'accuracy': [float(x) for x in history.history['accuracy']],
    'val_loss': [float(x) for x in history.history['val_loss']],
    'val_accuracy': [float(x) for x in history.history['val_accuracy']],
}
with open(history_path, 'w') as f:
    json.dump(history_dict, f, indent=2)
print(f"✓ Training history saved to {history_path}")

print("\n" + "="*50)
print("✓ Model training complete!")
print("="*50)
print("\nYou can now:")
print("1. Refresh http://localhost:3000 to use the frontend")
print("2. Test the API at http://localhost:8001/docs")
print("3. Upload signatures to verify them")
