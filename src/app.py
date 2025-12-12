"""
FastAPI Backend for Signature Verification
Proper Siamese CNN with Euclidean distance-based similarity
"""
import os
import json
import numpy as np
import cv2
import tensorflow as tf
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import io
from pathlib import Path

# Initialize FastAPI app
app = FastAPI(
    title="Signature Verification API",
    description="API for verifying signatures using Siamese CNN with contrastive loss",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
MODEL = None
BASE_NETWORK = None
OPTIMAL_THRESHOLD = 0.5  # Will be loaded from file
METADATA = {}


def load_models():
    """Load trained models and optimal threshold"""
    global MODEL, BASE_NETWORK, OPTIMAL_THRESHOLD
    
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_path = os.path.join(base_path, 'models')
    
    model_path = os.path.join(models_path, 'siamese_best.h5')
    base_model_path = os.path.join(models_path, 'base_network.h5')
    threshold_path = os.path.join(models_path, 'optimal_threshold.json')
    
    try:
        # Enable unsafe deserialization for custom loss
        import keras
        keras.config.enable_unsafe_deserialization()
        
        # Define custom objects
        def euclidean_distance(vects):
            x, y = vects
            sum_square = tf.reduce_sum(tf.square(x - y), axis=1, keepdims=True)
            return tf.sqrt(tf.maximum(sum_square, 1e-7))
        
        def contrastive_loss(y_true, y_pred, margin=1.0):
            square_pred = tf.square(y_pred)
            square_margin = tf.square(tf.maximum(margin - y_pred, 0))
            return tf.reduce_mean(y_true * square_pred + (1 - y_true) * square_margin)
        
        custom_objects = {
            'euclidean_distance': euclidean_distance,
            'contrastive_loss': contrastive_loss,
        }
        
        if os.path.exists(model_path):
            MODEL = tf.keras.models.load_model(model_path, custom_objects=custom_objects, safe_mode=False)
            print("[OK] Siamese model loaded successfully")
        else:
            print(f"[!] Model not found at {model_path}")
            print("  Please train the model first using train_siamese_fixed.py")
        
        if os.path.exists(base_model_path):
            BASE_NETWORK = tf.keras.models.load_model(base_model_path, safe_mode=False)
            print("[OK] Base network loaded successfully")
        
        # Load optimal threshold
        if os.path.exists(threshold_path):
            with open(threshold_path, 'r') as f:
                threshold_data = json.load(f)
                OPTIMAL_THRESHOLD = threshold_data.get('optimal_threshold', 0.5)
                print(f"[OK] Optimal threshold loaded: {OPTIMAL_THRESHOLD:.4f}")
        else:
            print(f"[!] Threshold file not found. Using default: {OPTIMAL_THRESHOLD}")
            
    except Exception as e:
        print(f"[ERROR] Error loading models: {e}")
        import traceback
        traceback.print_exc()


def preprocess_signature(file_bytes):
    """Preprocess signature image (same as training)"""
    try:
        # Read image
        nparr = np.frombuffer(file_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise ValueError("Could not decode image")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Invert if needed (signature is dark on light background)
        if np.mean(gray) > 127:
            gray = 255 - gray
        
        # Thresholding
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        # Find contours and crop
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            x_min, y_min = float('inf'), float('inf')
            x_max, y_max = -float('inf'), -float('inf')
            
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                x_min = min(x_min, x)
                y_min = min(y_min, y)
                x_max = max(x_max, x + w)
                y_max = max(y_max, y + h)
            
            if x_min != float('inf'):
                padding = 10
                x_min = max(0, x_min - padding)
                y_min = max(0, y_min - padding)
                x_max = min(binary.shape[1], x_max + padding)
                y_max = min(binary.shape[0], y_max + padding)
                binary = binary[y_min:y_max, x_min:x_max]
        
        # Resize to 128x128
        h, w = binary.shape
        aspect_ratio = w / h
        
        if aspect_ratio > 1:
            new_w = 128
            new_h = int(128 / aspect_ratio)
        else:
            new_h = 128
            new_w = int(128 * aspect_ratio)
        
        resized = cv2.resize(binary, (new_w, new_h), interpolation=cv2.INTER_AREA)
        
        canvas = np.ones((128, 128), dtype=np.uint8) * 255
        y_offset = (128 - new_h) // 2
        x_offset = (128 - new_w) // 2
        canvas[y_offset:y_offset + new_h, x_offset:x_offset + new_w] = resized
        
        # Normalize to 0-1
        normalized = canvas.astype(np.float32) / 255.0
        normalized = np.expand_dims(normalized, axis=-1)
        
        return normalized
        
    except Exception as e:
        raise ValueError(f"Preprocessing failed: {str(e)}")


def compute_similarity(img1, img2):
    """
    Compute similarity score using Euclidean distance
    Returns distance (0 = identical, large = different)
    """
    try:
        if BASE_NETWORK is None:
            raise ValueError("Model not loaded")
        
        # Add batch dimension
        img1_batch = np.expand_dims(img1, axis=0)
        img2_batch = np.expand_dims(img2, axis=0)
        
        # Get embeddings from base network
        embed1 = BASE_NETWORK.predict(img1_batch, verbose=0)
        embed2 = BASE_NETWORK.predict(img2_batch, verbose=0)
        
        # Compute Euclidean distance
        distance = np.sqrt(np.sum((embed1 - embed2) ** 2))
        
        return float(distance)
        
    except Exception as e:
        raise ValueError(f"Similarity computation failed: {str(e)}")


@app.on_event("startup")
async def startup_event():
    """Load models on startup"""
    load_models()
    print("\n" + "="*50)
    print("Signature Verification API is running")
    print(f"Threshold: {OPTIMAL_THRESHOLD:.4f}")
    print("="*50)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Signature Verification API",
        "version": "2.0.0",
        "model": "Siamese CNN with Contrastive Loss",
        "endpoints": {
            "health": "/health",
            "verify": "/verify",
            "verify-batch": "/verify-batch",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health():
    """Health check"""
    model_loaded = MODEL is not None and BASE_NETWORK is not None
    return {
        "status": "healthy",
        "model_loaded": model_loaded,
        "threshold": OPTIMAL_THRESHOLD
    }


@app.post("/verify")
async def verify(file1: UploadFile = File(...), file2: UploadFile = File(...), threshold: float = Form(None)):
    """
    Verify two signatures
    Returns: {
        "distance": float,
        "similarity": float (0-1, inverted distance),
        "decision": "genuine" or "forged",
        "confidence": float,
        "threshold_used": float
    }
    """
    try:
        if MODEL is None or BASE_NETWORK is None:
            raise HTTPException(status_code=503, detail="Model not loaded")
        
        # Convert threshold to float if provided
        threshold_to_use = OPTIMAL_THRESHOLD
        if threshold is not None:
            try:
                threshold_to_use = float(threshold)
            except (ValueError, TypeError):
                threshold_to_use = OPTIMAL_THRESHOLD
        
        # Read files
        file1_bytes = await file1.read()
        file2_bytes = await file2.read()
        
        # Preprocess
        img1 = preprocess_signature(file1_bytes)
        img2 = preprocess_signature(file2_bytes)
        
        # Compute distance
        distance = compute_similarity(img1, img2)
        
        # Convert distance to similarity (0-1, where 1 = identical)
        # Using sigmoid: similarity = 1 / (1 + distance)
        similarity = 1.0 / (1.0 + distance)
        
        # Decision based on threshold
        # Lower distance = more similar = genuine
        is_genuine = distance < threshold_to_use
        decision = "genuine" if is_genuine else "forged"
        
        # Confidence is how far from threshold
        confidence = abs(distance - threshold_to_use)
        confidence = min(confidence / 2.0, 1.0)  # Normalize to 0-1
        
        return JSONResponse({
            "distance": distance,
            "similarity": similarity,
            "decision": decision,
            "confidence": confidence,
            "threshold_used": threshold_to_use,
            "is_genuine": is_genuine
        })
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/verify-batch")
async def verify_batch(files: list = File(...), threshold: float = None):
    """
    Verify multiple signature pairs
    Expected: list of files in pairs [sig1_a, sig1_b, sig2_a, sig2_b, ...]
    """
    try:
        if len(files) % 2 != 0:
            raise ValueError("Must provide even number of files (pairs)")
        
        results = []
        threshold_to_use = threshold if threshold is not None else OPTIMAL_THRESHOLD
        
        for i in range(0, len(files), 2):
            file1_bytes = await files[i].read()
            file2_bytes = await files[i+1].read()
            
            img1 = preprocess_signature(file1_bytes)
            img2 = preprocess_signature(file2_bytes)
            
            distance = compute_similarity(img1, img2)
            similarity = 1.0 / (1.0 + distance)
            is_genuine = distance < threshold_to_use
            
            results.append({
                "pair": i // 2 + 1,
                "distance": distance,
                "similarity": similarity,
                "decision": "genuine" if is_genuine else "forged",
                "threshold_used": threshold_to_use
            })
        
        return JSONResponse({"results": results})
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/info")
async def info():
    """Get model information"""
    try:
        model_loaded = MODEL is not None and BASE_NETWORK is not None
        
        info_dict = {
            "model_type": "Siamese CNN",
            "loss_function": "Contrastive Loss",
            "distance_metric": "Euclidean Distance",
            "model_loaded": model_loaded,
            "optimal_threshold": OPTIMAL_THRESHOLD,
            "decision_rule": f"distance < {OPTIMAL_THRESHOLD:.4f} => genuine"
        }
        
        return JSONResponse(content=info_dict, status_code=200)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    os.environ['MPLBACKEND'] = 'Agg'
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001,
        reload=False
    )
