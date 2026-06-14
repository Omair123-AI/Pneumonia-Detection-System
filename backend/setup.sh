#!/bin/bash
# ============================================================
#  PneumoScan AI — Backend Setup Script
# ============================================================

echo "🫁 PneumoScan AI — Backend Setup"
echo "================================="

# Check Python
if ! command -v python3 &>/dev/null; then
    echo "❌ Python 3 not found. Install from https://www.python.org"
    exit 1
fi
echo "✅ Python: $(python3 --version)"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null

# Install deps
echo "📥 Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

# Create folders
mkdir -p uploads reports

echo ""
echo "✅ Backend setup complete!"
echo ""
echo "Next steps:"
echo "  1. Download dataset from Kaggle and place in ../dataset/chest_xray/"
echo "  2. Train model:  python model/train_model.py"
echo "  3. Start server: python app.py"
