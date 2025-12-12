"""
Siamese Network Training Module
Trains a CNN-based Siamese network for signature verification
"""
import os
import json
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, Model
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.model_selection import train_test_split
import cv2
from pathlib import Path
from utils import create_directories_if_not_exist


class SiameseNetwork:
    """Siamese Network Model for Signature Verification"""
    
    def __init__(self, input_shape=(128, 128, 1)):
        self.input_shape = input_shape
        self.model = None
        self.siamese_model = None
        
    def build_base_network(self):
        """Build the base CNN network"""
        inputs = keras.Input(shape=self.input_shape)
        
        # First Conv Block
        x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(inputs)
        x = layers.BatchNormalization()(x)
        x = layers.MaxPooling2D((2, 2))(x)
        
        # Second Conv Block
        x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
        x = layers.BatchNormalization()(x)
        x = layers.MaxPooling2D((2, 2))(x)
        
        # Third Conv Block
        x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
        x = layers.BatchNormalization()(x)
        x = layers.MaxPooling2D((2, 2))(x)
        
        # Flatten and Dense layers
        x = layers.Flatten()(x)
        x = layers.Dense(256, activation='relu')(x)
        x = layers.Dropout(0.5)(x)
        
        # Embedding layer (128-dimensional embedding)
        outputs = layers.Dense(128, activation='sigmoid')(x)
        
        model = Model(inputs, outputs)
        return model
    
    def build_siamese_model(self):
        """Build the complete Siamese model"""
        # Build base network
        base_network = self.build_base_network()
        
        # Input layers for both images
        input_a = keras.Input(shape=self.input_shape)
        input_b = keras.Input(shape=self.input_shape)
        
        # Get embeddings for both images
        embedding_a = base_network(input_a)
        embedding_b = base_network(input_b)
        
        # L1 distance layer with output_shape specified
        l1_distance = layers.Lambda(
            lambda tensors: tf.abs(tensors[0] - tensors[1]),
            output_shape=lambda shapes: shapes[0]
        )([embedding_a, embedding_b])
        
        # Dense layer for similarity prediction
        dense = layers.Dense(128, activation='relu')(l1_distance)
        output = layers.Dense(1, activation='sigmoid')(dense)
        
        # Build model
        siamese_model = Model(inputs=[input_a, input_b], outputs=output)
        
        return siamese_model, base_network
    
    def compile_model(self, learning_rate=0.001):
        """Compile the Siamese model"""
        optimizer = keras.optimizers.Adam(learning_rate=learning_rate)
        self.siamese_model.compile(
            optimizer=optimizer,
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
    def train(self, X_train_a, X_train_b, y_train, 
              X_val_a, X_val_b, y_val,
              epochs=50, batch_size=32):
        """Train the Siamese model"""
        
        # Data augmentation
        datagen = ImageDataGenerator(
            rotation_range=15,
            width_shift_range=0.1,
            height_shift_range=0.1,
            zoom_range=0.2
        )
        
        # Define callbacks
        early_stopping = keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True
        )
        
        reduce_lr = keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7
        )
        
        # Train model
        history = self.siamese_model.fit(
            [X_train_a, X_train_b], y_train,
            validation_data=([X_val_a, X_val_b], y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=[early_stopping, reduce_lr],
            verbose=1
        )
        
        return history


class SiameseDataGenerator:
    """Generate positive and negative pairs for Siamese training"""
    
    def __init__(self, image_paths, labels, signer_ids):
        self.image_paths = image_paths
        self.labels = labels
        self.signer_ids = signer_ids
        self.images_cache = {}
    
    def load_image(self, path):
        """Load and preprocess image"""
        if path not in self.images_cache:
            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                raise ValueError(f"Failed to load image: {path}")
            img = img.astype(np.float32) / 255.0
            img = np.expand_dims(img, axis=-1)  # Add channel dimension
            self.images_cache[path] = img
        return self.images_cache[path]
    
    def generate_pairs(self, num_pairs=None):
        """Generate positive and negative pairs"""
        if num_pairs is None:
            num_pairs = len(self.image_paths) * 2
        
        pairs = []
        labels = []
        
        num_images = len(self.image_paths)
        
        for _ in range(num_pairs):
            # Randomly choose positive or negative pair
            if np.random.random() > 0.5:
                # Positive pair (same signer, genuine images)
                idx1 = np.random.randint(0, num_images)
                # Find another image from same signer
                same_signer_indices = np.where(
                    self.signer_ids == self.signer_ids[idx1]
                )[0]
                
                if len(same_signer_indices) > 1:
                    idx2 = np.random.choice(same_signer_indices)
                    if idx1 != idx2:
                        img1 = self.load_image(self.image_paths[idx1])
                        img2 = self.load_image(self.image_paths[idx2])
                        pairs.append([img1, img2])
                        labels.append(1)  # Same person
            else:
                # Negative pair (different signers)
                idx1 = np.random.randint(0, num_images)
                idx2 = np.random.randint(0, num_images)
                
                if self.signer_ids[idx1] != self.signer_ids[idx2]:
                    img1 = self.load_image(self.image_paths[idx1])
                    img2 = self.load_image(self.image_paths[idx2])
                    pairs.append([img1, img2])
                    labels.append(0)  # Different person
        
        return (
            np.array([p[0] for p in pairs]),
            np.array([p[1] for p in pairs]),
            np.array(labels)
        )


def train_siamese_model():
    """Main training function"""
    
    # Define paths
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path = os.path.join(base_path, 'data', 'csv', 'signature_metadata.csv')
    models_path = os.path.join(base_path, 'models')
    create_directories_if_not_exist(models_path)
    
    # Load metadata
    if not os.path.exists(csv_path):
        print(f"Error: Metadata file not found at {csv_path}")
        print("Please run preprocess.py first to generate preprocessed images.")
        return
    
    df = pd.read_csv(csv_path)
    
    # Prepare data
    image_paths = df['path'].values
    labels = df['label'].values
    signer_ids = df['signer_id'].values
    
    # Verify images exist
    existing_images = [p for p in image_paths if os.path.exists(p)]
    if not existing_images:
        print(f"Error: No preprocessed images found.")
        print(f"Please add signature images to data/raw/<signer_id>/ and run preprocess.py")
        return
    
    print(f"Found {len(existing_images)} preprocessed images")
    
    # Generate training pairs
    print("\nGenerating training pairs...")
    data_gen = SiameseDataGenerator(image_paths, labels, signer_ids)
    X_a, X_b, y = data_gen.generate_pairs(num_pairs=min(1000, len(existing_images) * 5))
    
    # Split into train and validation
    X_a_train, X_a_val, X_b_train, X_b_val, y_train, y_val = train_test_split(
        X_a, X_b, y, test_size=0.2, random_state=42
    )
    
    print(f"Training samples: {len(X_a_train)}")
    print(f"Validation samples: {len(X_a_val)}")
    
    # Build and train model
    print("\nBuilding Siamese Network...")
    siamese_net = SiameseNetwork()
    siamese_net.siamese_model, siamese_net.base_network = siamese_net.build_siamese_model()
    siamese_net.compile_model()
    
    print(siamese_net.siamese_model.summary())
    
    print("\nTraining model...")
    history = siamese_net.train(
        X_a_train, X_b_train, y_train,
        X_a_val, X_b_val, y_val,
        epochs=50,
        batch_size=32
    )
    
    # Save model
    model_path = os.path.join(models_path, 'siamese_best.h5')
    siamese_net.siamese_model.save(model_path)
    print(f"\nModel saved to: {model_path}")
    
    # Save base network separately
    base_model_path = os.path.join(models_path, 'base_network.h5')
    siamese_net.base_network.save(base_model_path)
    print(f"Base network saved to: {base_model_path}")
    
    # Save training history
    history_path = os.path.join(models_path, 'training_history.json')
    history_dict = {
        'loss': [float(x) for x in history.history['loss']],
        'accuracy': [float(x) for x in history.history['accuracy']],
        'val_loss': [float(x) for x in history.history['val_loss']],
        'val_accuracy': [float(x) for x in history.history['val_accuracy']]
    }
    with open(history_path, 'w') as f:
        json.dump(history_dict, f, indent=4)
    print(f"Training history saved to: {history_path}")


if __name__ == "__main__":
    train_siamese_model()
