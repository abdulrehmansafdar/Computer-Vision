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

## Approach & Tools

The BRISC dataset provides 512×512 brain MRI scans with segmentation masks (pixel values 1–8 for tumor sub-regions). Since YOLOv8 requires bounding boxes, we convert these masks to axis-aligned bounding boxes by finding non-zero pixel extents — merging all sub-regions into a single box per image. The tumor type (glioma / meningioma / pituitary) is read from the filename.

Training is done on Google Colab (GPU) via the provided notebook. The fine-tuned model is then served locally through a Flask web interface.

- **Framework:** PyTorch + Ultralytics YOLOv8
- **Training:** Google Colab (T4 GPU), 50 epochs, AdamW, cosine LR
- **Evaluation:** mAP@0.5, mAP@0.5:0.95, precision, recall
- **Web UI:** Flask, drag-and-drop upload, real-time inference
- **Format conversion:** NumPy-guided mask-to-bbox extraction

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
