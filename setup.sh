#!/bin/bash
# Quick Start Script for SmartSITE

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║         🏗️  SmartSITE Setup & Initialization             ║"
echo "║    Construction Site Safety Intelligence System v1.0      ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""

# Detect OS
if [[ "$OSTYPE" == "win32" ]] || [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
    VENV_ACTIVATE="object detection\Scripts\activate"
    PIP_CMD="object detection\Scripts\pip"
    PYTHON_CMD="object detection\Scripts\python"
else
    VENV_ACTIVATE="object detection/bin/activate"
    PIP_CMD="object detection/bin/pip"
    PYTHON_CMD="object detection/bin/python"
fi

echo "📦 Step 1: Creating Virtual Environment..."
if [ ! -d "object detection" ]; then
    python -m venv "object detection"
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

echo ""
echo "📦 Step 2: Activating Virtual Environment..."
source "$VENV_ACTIVATE"
echo "✓ Virtual environment activated"

echo ""
echo "📦 Step 3: Installing Dependencies..."
# Install with proper error handling
$PYTHON_CMD -m pip install --upgrade pip setuptools wheel
$PYTHON_CMD -m pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ All dependencies installed successfully"
else
    echo "❌ Installation failed. Please check errors above."
    exit 1
fi

echo ""
echo "╔═══════════════════════════════════════════════════════════╗"
echo "║            ✅ Setup Complete!                            ║"
echo "║                                                           ║"
echo "║  To run SmartSITE:                                        ║"
echo "║    • Demo mode: python main.py --demo                     ║"
echo "║    • Process video: python main.py --video video.mp4      ║"
echo "║    • Dashboard: python src/dashboard/app.py               ║"
echo "║                                                           ║"
echo "║  Next Steps:                                              ║"
echo "║    1. Place your construction site videos in data/raw/    ║"
echo "║    2. Run: python main.py --video data/raw/site.mp4       ║"
echo "║    3. Check results in data/processed/                    ║"
echo "║    4. View dashboard at http://localhost:5000             ║"
echo "║                                                           ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""
