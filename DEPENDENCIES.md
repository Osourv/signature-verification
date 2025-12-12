# Project Dependencies for Signature Verification System

## Backend Dependencies

### Deep Learning & ML
- **tensorflow** (>=2.12.0) - Deep learning framework
- **keras** (>=2.12.0) - Neural network API
- **numpy** (>=1.24.0) - Numerical computing
- **scikit-learn** (>=1.3.0) - Machine learning utilities
- **scipy** (>=1.11.0) - Scientific computing

### Image Processing
- **opencv-python** (>=4.8.0) - Computer vision library
- **Pillow** (>=10.0.0) - Image processing

### Web Framework
- **fastapi** (>=0.104.0) - Modern Python web framework
- **uvicorn** (>=0.24.0) - ASGI server
- **python-multipart** (>=0.0.6) - File upload support

### Data Processing
- **pandas** (>=2.0.0) - Data manipulation

### Visualization
- **matplotlib** (>=3.8.0) - Plotting library

## Frontend Dependencies

### Core
- react (^18.2.0)
- react-dom (^18.2.0)

### Build & Development
- react-scripts (5.0.1)

## Development Dependencies (Optional)

- pytest - Testing framework
- pytest-cov - Code coverage
- black - Code formatting
- pylint - Code linting
- jupyter - Notebook environment

## System Requirements

- Python 3.8+
- Node.js 14+ (for frontend)
- 4GB RAM minimum (8GB recommended)
- 2GB disk space for models

## Installation

```bash
# Install all Python dependencies
pip install -r requirements.txt

# Install frontend dependencies
cd frontend
npm install
```

## Version Notes

- TensorFlow 2.12+ requires Python 3.9+
- Some systems may need specific OpenCV version (opencv-python-headless for servers)
- GPU support requires CUDA 11.8+ and cuDNN 8.6+
