# CV Project Memory

## Project Overview
- **Project**: Hybrid Medical AI System for Nasopharyngeal Carcinoma (NPC) Analysis
- **Dataset**: NPC MRI Dataset from Scientific Data Journal
- **Scope**: Classification, Detection, Segmentation

## Current Status

### Week 1 (Due: 12-05-2026) - COMPLETED
- [x] Dataset proposal document
- [x] Data download and cleaning
- [x] Mini annotation tool development
- [x] 20 sample annotations

### Week 2 (Due: 19-05-2026) - COMPLETED
- [x] Dataset selection - BRISC 2025 Brain Tumor Dataset
- [x] Classification model training (ResNet50, 4 epochs)
- [x] Training accuracy: 99.42%
- [x] Validation accuracy: 98.30%
- [x] Test accuracy: 98.20%
- [x] Saved model: `outputs/classification/best_model.pth`
- [x] Saved metrics: `outputs/classification/test_results.json`
- [x] Training plots: `outputs/classification/training_plots.png`
- [x] Confusion matrix: `outputs/classification/confusion_matrix.png`

### Week 3 (Due: 26-05-2026) - COMPLETED
- [x] Detection data preparation (seg masks → YOLO bboxes)
- [x] Detection model wrapper (YOLOv8)
- [x] Training config script
- [x] Evaluation script (mAP)
- [x] Colab notebook for GPU training
- [x] Detection web interface (Flask, port 5001)
- [x] Actually train on Colab and download model
- [x] Test web interface with fine-tuned model

### Week 4 (Due: 02-06-2026) - IN PROGRESS
- [x] Segmentation data loader
- [x] Segmentation model (U-Net)
- [x] Training script
- [x] Evaluation script (Dice, IoU)
- [x] Colab notebook for GPU training
- [x] Segmentation web interface (Flask, port 5002)
- [x] Actually train on Colab and download model
- [ ] Research paper writing
- [ ] Video demo

### Week 5 (Due: 09-06-2026)
- [ ] Final submission
- [ ] Video demo completion

## Dataset Information
### ACTUAL DATASET: BRISC Brain Tumor Dataset (DOWNLOADED)

- **Name**: BRISC (BRain tumor Image Segmentation and Classification)
- **Source**: Scientific Data Journal + Kaggle
- **Downloaded From**: Kaggle BRISC 2025 Dataset
- **Location**: `CV_Project/data/`
- **Total Files**: 15,591 files

#### Structure:
```
data/
├── classification_task/
│   ├── train/  (5,000 images)
│   │   ├── glioma/        (1,147)
│   │   ├── meningioma/    (1,329)
│   │   ├── no_tumor/      (1,067)
│   │   └── pituitary/      (1,457)
│   └── test/
│
└── segmentation_task/
    ├── train/
    │   ├── images/         (3,933)
    │   └── masks/          (3,933)
    └── test/
```

#### Image Details:
- **Format**: PNG
- **Size**: 512×512 pixels (segmentation)
- **Size**: 256×256 pixels (classification)
- **Modality**: T1-weighted CE-MRI
- **Classes**: 4 (glioma, meningioma, pituitary, no_tumor)
- **Views**: Axial, Sagittal, Coronal

#### Filename Format:
`brisc2025_train_04578_pi_sa_t1.png`
- pi = pituitary class
- sa = sagittal view
- t1 = T1-weighted

## Annotator Tool
- **Framework**: PyQt5 / Tkinter (to be decided)
- **Features**: Bounding box, polygon, brush tools
- **Output**: COCO format / custom JSON

## Output Folders
- **annotations/** - 20 sample annotations (bounding boxes + YOLO format)

## Key Files
- `annotator/medical_image_annotator.py` - Main annotator app
- `src/classification/model.py` - Classification model (ResNet50/EfficientNet)
- `src/classification/train.py` - Training script
- `src/classification/evaluate.py` - Evaluation script
- `notebooks/classification_training.ipynb` - Colab notebook for GPU training
- `src/detection/` - Detection models (YOLOv8)
- `src/detection/prepare_data.py` - Segmentation mask → YOLO bbox conversion
- `src/detection/model.py` - YOLOv8 wrapper
- `src/detection/train.py` - Training config
- `src/detection/evaluate.py` - mAP evaluation
- `src/detection/web_interface/` - Flask detection demo
- `notebooks/detection_training.ipynb` - Colab notebook for GPU training
- `data/detection_task/` - Detection-format dataset (3,344 train / 589 val / 860 test)
- `src/segmentation/` - Segmentation models (U-Net)
- `src/segmentation/data.py` - Segmentation dataset + dataloader
- `src/segmentation/model.py` - U-Net architecture
- `src/segmentation/train.py` - Training script (BCE + Dice loss)
- `src/segmentation/evaluate.py` - Dice & IoU evaluation
- `src/segmentation/web_interface/` - Flask segmentation demo (port 5002)
- `notebooks/segmentation_training.ipynb` - Colab notebook for GPU training

## Notes
- Created: 08-05-2026
- User preferences: Healthcare/medical imaging focus
- Will analyze code before suggesting changes
- **Week 2 note**: Local CPU ~25min/epoch for ResNet50. Use Colab (`notebooks/classification_training.ipynb`) for full 30-epoch GPU training (~4-5 hours on T4).
