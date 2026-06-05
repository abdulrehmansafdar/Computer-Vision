#!/usr/bin/env bash
cd "$(dirname "$0")/../.."
echo "Starting Brain Tumor Segmentation Demo..."
echo "Open http://127.0.0.1:5002 in your browser"
python src/segmentation/web_interface/app.py
