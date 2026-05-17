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

### Week 3 (Due: 26-05-2026)
- [ ] Object detection training
- [ ] Testing and mAP evaluation

### Week 4 (Due: 02-06-2026)
- [ ] Segmentation model training
- [ ] Evaluation metrics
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
- **Size**: 256×256 pixels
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
- `src/detection/` - Detection models (YOLO/RT-DETR)
- `src/segmentation/` - Segmentation models (U-Net/SAM)

## Notes
- Created: 08-05-2026
- User preferences: Healthcare/medical imaging focus
- Will analyze code before suggesting changes
- **Week 2 note**: Local CPU ~25min/epoch for ResNet50. Use Colab (`notebooks/classification_training.ipynb`) for full 30-epoch GPU training (~4-5 hours on T4).
