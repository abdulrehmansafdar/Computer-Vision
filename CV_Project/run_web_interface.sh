#!/bin/bash

# Brain Tumor Classification Web Interface Startup Script
# This script starts the Flask web app for model demonstration

echo ""
echo "================================================"
echo "  Brain Tumor Classification Web Interface"
echo "================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "Error: Python is not installed"
    exit 1
fi

# Use python3 if available, otherwise python
PYTHON_CMD="python3"
if ! command -v python3 &> /dev/null; then
    PYTHON_CMD="python"
fi

# Check if model exists
if [ ! -f "outputs/classification/best_model.pth" ]; then
    echo ""
    echo "WARNING: Model file not found!"
    echo "Path: outputs/classification/best_model.pth"
    echo ""
    echo "Please train the model first:"
    echo "  $PYTHON_CMD src/classification/train.py"
    echo ""
    exit 1
fi

echo "Model found: outputs/classification/best_model.pth"
echo ""
echo "Starting Flask application..."
echo ""

# Start the Flask app
$PYTHON_CMD src/classification/web_interface/app.py

# If app exits, show message
echo ""
echo "Application stopped."
