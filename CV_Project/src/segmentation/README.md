# Brain Tumor Segmentation - Demo Instructions

## One-Command Start

**Windows:** Double-click `run_demo.bat`
**Mac/Linux:** Double-click `run_demo.sh` or run `bash run_demo.sh`

## Manual Start

```bash
python src/segmentation/web_interface/app.py
```

Opens at **http://127.0.0.1:5002**

## What It Does

Upload a brain MRI scan and see the tumor segmentation mask overlaid on the image. Shows:
- Input image, overlay, and binary mask side by side
- Tumor area percentage
- Pixel count

## Requirements

- Python 3.8+
- Dependencies installed: `pip install -r requirements.txt`
- A trained model at `outputs/segmentation/best_model.pth`

## Model

- **Architecture:** U-Net (PyTorch)
- **Task:** Binary segmentation (tumor vs background)
- **Image size:** 512×512
- **Trained on:** BRISC dataset (3,933 train / 860 test images)
