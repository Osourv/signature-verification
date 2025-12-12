#!/bin/bash

# Signature Verification System - Setup Script for macOS/Linux

echo ""
echo "============================================================"
echo "  SIGNATURE VERIFICATION SYSTEM - SETUP (macOS/Linux)"
echo "============================================================"
echo ""

# Check Python
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python: $python_version"

if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 not found. Please install Python 3.8+"
    exit 1
fi

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "Error: Could not create virtual environment"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install dependencies
echo ""
echo "Installing Python dependencies (this may take a few minutes)..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "Warning: Some dependencies may have failed to install"
fi

# Create directories
echo ""
echo "Creating data directories..."
mkdir -p data/raw
mkdir -p data/preprocessed
mkdir -p data/csv
mkdir -p models
mkdir -p results
mkdir -p logs

# Create sample signer directories
echo "Creating sample signer directories..."
mkdir -p data/raw/signer_001
mkdir -p data/raw/signer_002
mkdir -p data/raw/signer_003

# Check for Node.js (optional)
if command -v node &> /dev/null; then
    echo ""
    echo "Node.js found: $(node --version)"
    echo "You can install frontend dependencies:"
    echo "  cd frontend && npm install"
else
    echo ""
    echo "Note: Node.js not found (frontend requires it)"
    echo "Install from: https://nodejs.org/"
fi

# Print completion message
echo ""
echo "============================================================"
echo "SETUP COMPLETE!"
echo "============================================================"
echo ""
echo "Next Steps:"
echo ""
echo "1. Read the documentation:"
echo "   - QUICKSTART.md (5-minute guide)"
echo "   - README.md (full documentation)"
echo ""
echo "2. Add signature images:"
echo "   - Place images in data/raw/<signer_id>/"
echo ""
echo "3. Preprocess images:"
echo "   cd src"
echo "   python preprocess.py"
echo ""
echo "4. Train model:"
echo "   python train_siamese.py"
echo ""
echo "5. Start backend:"
echo "   python app.py"
echo ""
echo "6. (Optional) Start frontend:"
echo "   cd frontend"
echo "   npm install"
echo "   npm start"
echo ""
echo "For detailed instructions, see INSTALLATION.md"
echo ""
echo "============================================================"
echo ""
