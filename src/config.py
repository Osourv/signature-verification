"""
Configuration file for the Signature Verification System
"""

# Model Configuration
MODEL_CONFIG = {
    'input_shape': (128, 128, 1),
    'conv_filters': [32, 64, 128],
    'dense_units': 256,
    'embedding_dim': 128,
    'dropout_rate': 0.5,
    'learning_rate': 0.001,
}

# Training Configuration
TRAINING_CONFIG = {
    'epochs': 50,
    'batch_size': 32,
    'validation_split': 0.2,
    'early_stopping_patience': 10,
    'reduce_lr_patience': 5,
}

# Preprocessing Configuration
PREPROCESSING_CONFIG = {
    'target_size': 128,
    'blur_kernel': (5, 5),
    'padding': 10,
    'normalization_scale': 255.0,
}

# API Configuration
API_CONFIG = {
    'host': '0.0.0.0',
    'port': 8000,
    'reload': True,
    'threshold': 0.5,
}

# Paths
PATHS = {
    'raw_data': 'data/raw',
    'preprocessed_data': 'data/preprocessed',
    'csv_data': 'data/csv',
    'models': 'models',
    'results': 'results',
    'logs': 'logs',
}
