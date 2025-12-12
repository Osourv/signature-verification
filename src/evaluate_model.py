"""
Model Evaluation Module
Evaluates trained Siamese network on test dataset
Generates metrics and visualizations
"""
import os
import json
import numpy as np
import pandas as pd
import cv2
import matplotlib.pyplot as plt
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_curve, auc, roc_auc_score
)
from sklearn.model_selection import train_test_split
import tensorflow as tf
from pathlib import Path
from utils import create_directories_if_not_exist


class SiameseEvaluator:
    """Evaluate Siamese Network Performance"""
    
    def __init__(self, model_path, base_network_path=None):
        self.model = tf.keras.models.load_model(model_path)
        self.base_network = None
        if base_network_path:
            self.base_network = tf.keras.models.load_model(base_network_path)
    
    def load_image(self, path):
        """Load and preprocess image"""
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError(f"Failed to load image: {path}")
        img = img.astype(np.float32) / 255.0
        img = np.expand_dims(img, axis=-1)
        return img
    
    def compute_similarity(self, img1_path, img2_path):
        """Compute similarity score between two images"""
        img1 = self.load_image(img1_path)
        img2 = self.load_image(img2_path)
        
        img1 = np.expand_dims(img1, axis=0)
        img2 = np.expand_dims(img2, axis=0)
        
        similarity = self.model.predict([img1, img2], verbose=0)[0][0]
        return float(similarity)
    
    def compute_embeddings(self, image_paths):
        """Compute embeddings for a set of images"""
        embeddings = []
        for path in image_paths:
            img = self.load_image(path)
            img = np.expand_dims(img, axis=0)
            
            if self.base_network:
                embedding = self.base_network.predict(img, verbose=0)[0]
            else:
                # Use model's first layer output (embedding)
                embedding = self.model.layers[0].output
                embedding = embedding
            
            embeddings.append(embedding)
        
        return np.array(embeddings)
    
    def compute_l1_distances(self, embeddings1, embeddings2):
        """Compute L1 distances between embedding pairs"""
        distances = np.abs(embeddings1 - embeddings2)
        return np.linalg.norm(distances, axis=1)
    
    def evaluate(self, X_a, X_b, y_true, threshold=0.5):
        """Evaluate model on test set"""
        
        # Get predictions
        y_pred_prob = self.model.predict([X_a, X_b], verbose=0)
        y_pred = (y_pred_prob >= threshold).astype(int).flatten()
        
        # Compute metrics
        accuracy = accuracy_score(y_true, y_pred)
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        
        # ROC curve and AUC
        fpr, tpr, roc_thresholds = roc_curve(y_true, y_pred_prob.flatten())
        roc_auc = auc(fpr, tpr)
        
        # Equal Error Rate (EER)
        eer = self.compute_eer(fpr, tpr)
        
        # Confusion Matrix
        cm = confusion_matrix(y_true, y_pred)
        
        metrics = {
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'roc_auc': float(roc_auc),
            'equal_error_rate': float(eer),
            'threshold': float(threshold)
        }
        
        return {
            'metrics': metrics,
            'y_pred': y_pred,
            'y_pred_prob': y_pred_prob.flatten(),
            'confusion_matrix': cm,
            'fpr': fpr,
            'tpr': tpr,
            'roc_thresholds': roc_thresholds
        }
    
    def compute_eer(self, fpr, tpr):
        """Compute Equal Error Rate"""
        fnr = 1 - tpr
        eer = fpr[np.nanargmin(np.absolute((fnr - fpr)))]
        return eer
    
    def plot_confusion_matrix(self, cm, save_path):
        """Plot and save confusion matrix"""
        plt.figure(figsize=(8, 6))
        plt.imshow(cm, cmap='Blues', interpolation='nearest')
        plt.title('Confusion Matrix', fontsize=16)
        plt.colorbar()
        
        # Add text annotations
        for i in range(cm.shape[0]):
            for j in range(cm.shape[1]):
                plt.text(j, i, str(cm[i, j]), ha='center', va='center',
                        color='white' if cm[i, j] > cm.max() / 2 else 'black',
                        fontsize=14)
        
        plt.ylabel('True Label', fontsize=12)
        plt.xlabel('Predicted Label', fontsize=12)
        plt.xticks([0, 1], ['Different', 'Same'])
        plt.yticks([0, 1], ['Different', 'Same'])
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Confusion matrix saved to: {save_path}")
    
    def plot_roc_curve(self, fpr, tpr, roc_auc, save_path):
        """Plot and save ROC curve"""
        plt.figure(figsize=(10, 8))
        plt.plot(fpr, tpr, color='darkorange', lw=2, 
                label=f'ROC curve (AUC = {roc_auc:.3f})')
        plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random Classifier')
        
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate', fontsize=12)
        plt.ylabel('True Positive Rate', fontsize=12)
        plt.title('ROC Curve', fontsize=16)
        plt.legend(loc="lower right", fontsize=11)
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"ROC curve saved to: {save_path}")
    
    def plot_embedding_scatter(self, embeddings, labels, save_path):
        """Plot embedding scatter plot using t-SNE"""
        from sklearn.manifold import TSNE
        
        # Apply t-SNE
        tsne = TSNE(n_components=2, random_state=42, perplexity=30)
        embeddings_2d = tsne.fit_transform(embeddings)
        
        plt.figure(figsize=(10, 8))
        scatter = plt.scatter(embeddings_2d[:, 0], embeddings_2d[:, 1], 
                            c=labels, cmap='viridis', s=100, alpha=0.6)
        plt.colorbar(scatter, label='Label')
        plt.xlabel('t-SNE Component 1', fontsize=12)
        plt.ylabel('t-SNE Component 2', fontsize=12)
        plt.title('Embedding Space Visualization (t-SNE)', fontsize=16)
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Embedding scatter plot saved to: {save_path}")


def evaluate_siamese_model():
    """Main evaluation function"""
    
    # Define paths
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path = os.path.join(base_path, 'data', 'csv', 'signature_metadata.csv')
    models_path = os.path.join(base_path, 'models')
    results_path = os.path.join(base_path, 'results')
    create_directories_if_not_exist(results_path)
    
    # Check if model exists
    model_path = os.path.join(models_path, 'siamese_best.h5')
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        print("Please run train_siamese.py first to train the model.")
        return
    
    # Load metadata
    if not os.path.exists(csv_path):
        print(f"Error: Metadata file not found at {csv_path}")
        return
    
    df = pd.read_csv(csv_path)
    image_paths = df['path'].values
    labels = df['label'].values
    signer_ids = df['signer_id'].values
    
    # Filter to existing images
    valid_indices = [i for i, p in enumerate(image_paths) if os.path.exists(p)]
    image_paths = image_paths[valid_indices]
    labels = labels[valid_indices]
    signer_ids = signer_ids[valid_indices]
    
    if len(valid_indices) < 10:
        print(f"Error: Not enough images for evaluation ({len(valid_indices)} found)")
        return
    
    # Generate test pairs
    from train_siamese import SiameseDataGenerator
    
    print(f"\nGenerating test pairs from {len(image_paths)} images...")
    data_gen = SiameseDataGenerator(image_paths, labels, signer_ids)
    X_a, X_b, y = data_gen.generate_pairs(num_pairs=min(500, len(image_paths) * 2))
    
    # Split into test set
    X_a_train, X_a_test, X_b_train, X_b_test, y_train, y_test = train_test_split(
        X_a, X_b, y, test_size=0.3, random_state=42
    )
    
    # Initialize evaluator
    print("\nEvaluating model...")
    evaluator = SiameseEvaluator(
        model_path,
        os.path.join(models_path, 'base_network.h5')
    )
    
    # Evaluate
    results = evaluator.evaluate(X_a_test, X_b_test, y_test, threshold=0.5)
    
    # Print metrics
    print("\n" + "="*50)
    print("EVALUATION METRICS")
    print("="*50)
    for metric, value in results['metrics'].items():
        print(f"{metric.upper()}: {value:.4f}")
    print("="*50)
    
    # Save metrics
    metrics_path = os.path.join(results_path, 'metrics.json')
    with open(metrics_path, 'w') as f:
        json.dump(results['metrics'], f, indent=4)
    print(f"Metrics saved to: {metrics_path}")
    
    # Generate visualizations
    print("\nGenerating visualizations...")
    
    # Confusion Matrix
    evaluator.plot_confusion_matrix(
        results['confusion_matrix'],
        os.path.join(results_path, 'confusion_matrix.png')
    )
    
    # ROC Curve
    evaluator.plot_roc_curve(
        results['fpr'], results['tpr'], results['metrics']['roc_auc'],
        os.path.join(results_path, 'roc_curve.png')
    )
    
    # Embedding Scatter Plot
    try:
        all_embeddings = evaluator.compute_embeddings(image_paths[:100])  # Use first 100 for visualization
        evaluator.plot_embedding_scatter(
            all_embeddings,
            labels[:100],
            os.path.join(results_path, 'embedding_scatter.png')
        )
    except Exception as e:
        print(f"Could not generate embedding scatter plot: {e}")
    
    print("\nEvaluation complete!")


if __name__ == "__main__":
    evaluate_siamese_model()
