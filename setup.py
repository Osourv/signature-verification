#!/usr/bin/env python3
"""
Signature Verification System - Setup Script
Helps with initial project setup and configuration
"""

import os
import sys
import subprocess
from pathlib import Path


def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    dirs = [
        "data/raw",
        "data/preprocessed", 
        "data/csv",
        "models",
        "results",
        "logs"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"  ✓ Created: {dir_path}")
    
    print("✅ Directories created\n")


def check_python():
    """Check Python version"""
    print("🔍 Checking Python version...")
    
    version = sys.version_info
    print(f"  Python: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("  ✗ Python 3.8+ required")
        return False
    
    print("  ✓ Python version OK\n")
    return True


def check_nodejs():
    """Check Node.js installation (optional)"""
    print("🔍 Checking Node.js (optional)...")
    
    try:
        result = subprocess.run(
            ["node", "--version"],
            capture_output=True,
            text=True
        )
        print(f"  Node.js: {result.stdout.strip()}")
        print("  ✓ Node.js found\n")
        return True
    except:
        print("  ⓘ Node.js not found (frontend requires it)\n")
        return False


def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing Python dependencies...")
    print("  (This may take a few minutes...)\n")
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
            check=True
        )
        print("\n✅ Dependencies installed\n")
        return True
    except subprocess.CalledProcessError:
        print("\n✗ Failed to install dependencies")
        print("  Try: pip install -r requirements.txt\n")
        return False


def install_frontend_deps():
    """Install frontend dependencies"""
    print("📦 Installing frontend dependencies...")
    print("  (This may take a few minutes...)\n")
    
    try:
        os.chdir("frontend")
        subprocess.run(["npm", "install"], check=True)
        os.chdir("..")
        print("\n✅ Frontend dependencies installed\n")
        return True
    except subprocess.CalledProcessError:
        print("\n⚠️  Failed to install frontend dependencies")
        print("  You can install manually: cd frontend && npm install\n")
        return False
    except FileNotFoundError:
        print("\n⚠️  npm not found. Install Node.js to use frontend\n")
        return False


def create_sample_data():
    """Create sample directory structure for data"""
    print("📝 Creating sample data directories...")
    
    sample_signers = ["signer_001", "signer_002", "signer_003"]
    
    for signer in sample_signers:
        Path(f"data/raw/{signer}").mkdir(parents=True, exist_ok=True)
        print(f"  ✓ Created: data/raw/{signer}")
    
    print("\n  📌 Add your signature images to these directories:")
    print("     - Place .png or .jpg files in data/raw/<signer_id>/")
    print("     - Use naming: signature_<number>_genuine.png or signature_<number>_forged.png\n")


def print_next_steps():
    """Print next steps"""
    print("\n" + "="*60)
    print("✅ SETUP COMPLETE!")
    print("="*60 + "\n")
    
    print("📚 Next Steps:\n")
    print("1. Read the documentation:")
    print("   → QUICKSTART.md (5-minute guide)")
    print("   → README.md (full documentation)\n")
    
    print("2. Add your signature images:")
    print("   → Place images in data/raw/<signer_id>/\n")
    
    print("3. Preprocess images:")
    print("   → cd src")
    print("   → python preprocess.py\n")
    
    print("4. Train the model:")
    print("   → python train_siamese.py\n")
    
    print("5. Start the backend:")
    print("   → python app.py\n")
    
    print("6. (Optional) Start the frontend:")
    print("   → cd frontend")
    print("   → npm start\n")
    
    print("📖 View all documentation in INDEX.md\n")
    print("="*60)


def main():
    """Main setup function"""
    print("\n" + "="*60)
    print("🎯 SIGNATURE VERIFICATION SYSTEM - SETUP")
    print("="*60 + "\n")
    
    # Check Python
    if not check_python():
        print("❌ Setup failed: Python 3.8+ required")
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Check Node.js (optional)
    has_nodejs = check_nodejs()
    
    # Install dependencies
    if not install_dependencies():
        print("⚠️  Continue setup but dependencies missing")
    
    # Install frontend dependencies
    if has_nodejs:
        try:
            install_frontend_deps()
        except:
            print("⚠️  Frontend setup optional - install manually later")
    
    # Create sample data
    create_sample_data()
    
    # Print next steps
    print_next_steps()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Setup error: {e}")
        sys.exit(1)
