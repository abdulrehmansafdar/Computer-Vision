# Brain Tumor Detection - Demo Instructions

## One-Command Start

**Windows:** Double-click `run_demo.bat`
**Mac/Linux:** Double-click `run_demo.sh` or run `bash run_demo.sh`

## Manual Start

```bash
python src/detection/web_interface/app.py
```

## What It Does

Opens a web UI at **http://127.0.0.1:5001** where you can:
1. Drop or click to upload a brain MRI scan
2. Click "Detect Tumors"
3. See detected tumors with bounding boxes, class labels, and confidence scores

## Requirements

- Python 3.8+
- Dependencies installed: `pip install -r requirements.txt`
- A trained model at `outputs/detection/best_model.pt` (provided)

## Model

- **Architecture:** YOLOv8
- **Classes:** glioma, meningioma, pituitary
- **Image size:** 512×512
- **Trained on:** BRISC dataset (3,344 train / 589 val / 860 test images)

## Project Structure

```
src/detection/
├── README.md           ← This file
├── run_demo.bat        ← Windows launcher
├── run_demo.sh         ← Mac/Linux launcher
├── prepare_data.py     ← Convert segmentation masks to YOLO bboxes
├── model.py            ← YOLOv8 wrapper
├── train.py            ← Training config
├── evaluate.py         ← mAP evaluation
└── web_interface/
    ├── app.py          ← Flask server
    ├── templates/      ← HTML templates
    └── static/         ← CSS & JS files
```
