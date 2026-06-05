#!/usr/bin/env bash
cd "$(dirname "$0")/../.."
echo "Starting Brain Tumor Detection Demo..."
echo "Open http://127.0.0.1:5001 in your browser"
python src/detection/web_interface/app.py
