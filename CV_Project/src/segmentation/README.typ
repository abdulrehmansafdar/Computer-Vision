= Brain Tumor Segmentation — Demo Instructions

== One-Click Start

*Windows:* Double-click `run_demo.bat`
*Mac / Linux:* Double-click `run_demo.sh` or run `bash run_demo.sh`

== Manual Start

```bash
python src/segmentation/web_interface/app.py
```

Opens at `http://127.0.0.1:5002`

== What It Does

Upload a brain MRI scan and see the tumor segmentation mask overlaid on the image. Shows:
- Input image, overlay, and binary mask side by side
- Tumor area percentage
- Pixel count

== Approach & Tools

The BRISC dataset provides 512×512 brain MRI scans with segmentation masks where pixel values 1–8 denote tumor sub-regions (necrosis, edema, enhancing tumor, etc.) and 247–255 denote skull / brain outline structures. We merge all tumor sub-region labels into a single binary foreground class and train a U-Net to predict tumor vs background.

Training is done on Google Colab (GPU) via the provided notebook. The model is then served locally through a Flask web interface that shows the input, overlay, and binary mask side by side.

- *Framework:* PyTorch (custom U-Net implementation)
- *Training:* Google Colab (T4 GPU), 30 epochs, BCE + Dice loss, AdamW, AMP
- *Evaluation:* Dice coefficient, IoU (Intersection over Union)
- *Web UI:* Flask, three-panel display (input / overlay / mask), tumor area stats
- *Mask processing:* NumPy-guided binary extraction of tumor sub-regions (labels 1–8)

== Requirements

- Python 3.8+
- Dependencies installed: `pip install -r requirements.txt`
- A trained model at `outputs/segmentation/best_model.pth`

== Model

#table(
  columns: (1fr, 2fr),
  [Architecture], [U-Net (PyTorch)],
  [Task], [Binary segmentation (tumor vs background)],
  [Image size], [512 × 512],
  [Training data], [BRISC dataset (3,933 train / 860 test)],
)
