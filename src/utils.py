"""
Utility functions for signature verification system
"""
import numpy as np
import cv2
import os
from pathlib import Path


def load_image(image_path):
    """Load image from file path"""
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Failed to load image: {image_path}")
    return img


def convert_to_grayscale(img):
    """Convert image to grayscale"""
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def apply_gaussian_blur(img, kernel_size=(5, 5)):
    """Apply Gaussian blur to image"""
    return cv2.GaussianBlur(img, kernel_size, 0)


def apply_otsu_threshold(img):
    """Apply Otsu's thresholding"""
    _, binary_img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binary_img


def crop_signature(img):
    """Crop image to remove white borders around signature"""
    if len(img.shape) == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img
    
    # Find contours
    contours, _ = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return img
    
    # Get bounding rectangle for all contours
    x_min, y_min, x_max, y_max = float('inf'), float('inf'), 0, 0
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        x_min = min(x_min, x)
        y_min = min(y_min, y)
        x_max = max(x_max, x + w)
        y_max = max(y_max, y + h)
    
    if x_min == float('inf'):
        return img
    
    # Add padding
    padding = 10
    x_min = max(0, x_min - padding)
    y_min = max(0, y_min - padding)
    x_max = min(img.shape[1], x_max + padding)
    y_max = min(img.shape[0], y_max + padding)
    
    return img[y_min:y_max, x_min:x_max]


def resize_and_pad(img, target_size=128):
    """Resize image and pad to target size (128x128)"""
    h, w = img.shape[:2]
    
    # Calculate aspect ratio
    aspect_ratio = w / h
    
    if aspect_ratio > 1:
        # Width is larger
        new_w = target_size
        new_h = int(target_size / aspect_ratio)
    else:
        # Height is larger
        new_h = target_size
        new_w = int(target_size * aspect_ratio)
    
    # Resize
    resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    # Pad to 128x128 with white background
    canvas = np.ones((target_size, target_size), dtype=np.uint8) * 255
    y_offset = (target_size - new_h) // 2
    x_offset = (target_size - new_w) // 2
    canvas[y_offset:y_offset + new_h, x_offset:x_offset + new_w] = resized
    
    return canvas


def normalize_image(img):
    """Normalize image pixel values to [0, 1]"""
    return img.astype(np.float32) / 255.0


def preprocess_signature(image_path):
    """Complete preprocessing pipeline for signature image"""
    # Load image
    img = load_image(image_path)
    
    # Convert to grayscale
    gray = convert_to_grayscale(img)
    
    # Apply Gaussian blur
    blurred = apply_gaussian_blur(gray)
    
    # Apply Otsu thresholding
    binary = apply_otsu_threshold(blurred)
    
    # Crop signature
    cropped = crop_signature(binary)
    
    # Resize and pad
    resized = resize_and_pad(cropped, target_size=128)
    
    # Normalize
    normalized = normalize_image(resized)
    
    return normalized


def create_directories_if_not_exist(directory):
    """Create directories if they don't exist"""
    Path(directory).mkdir(parents=True, exist_ok=True)


def ensure_project_structure(base_path):
    """Ensure all required directories exist"""
    directories = [
        "data/raw",
        "data/preprocessed",
        "data/csv",
        "models",
        "results",
        "logs"
    ]
    
    for directory in directories:
        dir_path = os.path.join(base_path, directory)
        create_directories_if_not_exist(dir_path)
