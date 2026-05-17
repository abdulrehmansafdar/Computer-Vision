# Computer Vision Project - Brain Tumor Analysis

## BRISC Dataset - Brain Tumor MRI Analysis

---

# WEEK 1 DETAILS (For Teacher Evaluation)

## Week 1 Overview
- **Due Date**: 12-05-2026 (Monday)
- **Date Range**: 05-05-2026 to 11-05-2026

## Week 1 Deliverables

| Deliverable | Status | Description |
|-------------|--------|-------------|
| ✅ Dataset Selection | DONE | BRISC Brain Tumor Dataset from Scientific Data |
| ✅ Dataset Download | DONE | Downloaded from Kaggle (BRISC) |
| ⏳ Custom Annotator | IN PROGRESS | PyQt5-based annotation tool |
| ⏳ Sample Annotations | PENDING | 20 sample annotations |

---

## Dataset Details (BRISC Dataset)

### What is BRISC?
**BRISC = BRain tumor Image Segmentation and Classification**

It is a Brain Tumor MRI Dataset published in **Scientific Data** journal (Nature), containing brain MRI scans with expert annotations for both classification and segmentation tasks.

### Dataset Source
- **Published In**: Scientific Data (Nature Journal)
- **DOI**: https://doi.org/10.1038/s41597-025-04707-4
- **Downloaded From**: Kaggle - BRISC 2025 Dataset
- **Citation**: Fateh, A. et al. (2025). BRISC: Annotated Dataset for Brain Tumor Segmentation and Classification

### Dataset Structure

```
CV_Project/data/
├── classification_task/
│   ├── train/
│   │   ├── glioma/        (1,147 images)
│   │   ├── meningioma/     (1,329 images)
│   │   ├── no_tumor/      (1,067 images)
│   │   └── pituitary/     (1,457 images)
│   └── test/
│       ├── glioma/
│       ├── meningioma/
│       ├── no_tumor/
│       └── pituitary/
│
├── segmentation_task/
│   ├── train/
│   │   ├── images/        (3,933 images)
│   │   └── masks/          (3,933 masks)
│   └── test/
│       ├── images/
│       └── masks/
│
└── manifest.csv           (Metadata file)
```

### Dataset Statistics

| Task | Set | Classes | Images |
|------|-----|---------|--------|
| Classification | Train | 4 (glioma, meningioma, pituitary, no_tumor) | 5,000 |
| Classification | Test | 4 | 1,000 |
| Segmentation | Train | - | 3,933 images + masks |
| Segmentation | Test | - | Available |

**Total Files Downloaded**: ~15,591 files

### Image Details

| Property | Value |
|----------|-------|
| **Format** | PNG / JPEG |
| **Size** | 256×256 pixels |
| **Modality** | T1-weighted Contrast-Enhanced MRI |
| **Views** | Axial, Sagittal, Coronal |
| **Color** | Grayscale |

### Class Descriptions

| Class | Full Name | Description |
|-------|-----------|-------------|
| **glioma** | Glioma | Cancer starting in brain nerve cells - most common primary brain tumor |
| **meningioma** | Meningioma | Tumor in the brain's protective lining - usually benign |
| **pituitary** | Pituitary Tumor | Tumor in pituitary gland affecting hormones |
| **no_tumor** | Normal | Healthy brain scan - no tumor present |

### Filename Format
Example: `brisc2025_train_04578_pi_sa_t1.png`

| Part | Meaning |
|------|---------|
| `brisc2025` | Dataset identifier |
| `train` | Training set |
| `04578` | Image ID number |
| `pi` | Class: pituitary |
| `sa` | View: sagittal |
| `t1` | Modality: T1-weighted |

---

## Why This Dataset?

### Meets Project Requirements:
1. ✅ **Healthcare/Medical** - Brain MRI scans (healthcare domain)
2. ✅ **Scientific Data Journal** - Published in Nature's Scientific Data
3. ✅ **Publicly Available** - Downloaded from Kaggle
4. ✅ **Supports All Tasks** - Classification, Detection, Segmentation

### Why Better Than Other Options:
- Has both **classification labels** AND **segmentation masks**
- Balanced classes for fair training
- Clean, pre-processed images
- Manageable size (~1 GB)

---

## Custom Annotation Tool

### What I Built:
A **PyQt5-based Medical Image Annotation Tool** that supports:
- Bounding Box annotation (for Object Detection)
- Polygon annotation (for Segmentation)
- Brush tool (for mask creation)
- Multiple classes (Glioma, Meningioma, Pituitary, etc.)
- Export to COCO JSON, YOLO format

### Files Created:
```
CV_Project/
├── annotator/
│   ├── medical_image_annotator.py    (Main PyQt5 GUI)
│   ├── annotator_cli.py              (Tkinter fallback)
│   └── README.md                     (Usage guide)
└── src/
    └── download_manager.py           (Dataset download helper)
```

### Tool Features:
- Load single image or folder
- Draw bounding boxes for tumors
- Draw polygons for precise boundaries
- Save annotations in JSON format
- Zoom and pan controls
- Class selection (4 tumor types)

---

## Week 1 Progress

### Completed:
1. ✅ Dataset research and selection
2. ✅ Dataset download (BRISC from Kaggle)
3. ✅ Project structure created
4. ✅ Custom annotation tool developed
5. ✅ Documentation created

### Pending:
1. ⏳ Test annotation tool on sample images
2. ⏳ Create 20 sample annotations
3. ⏳ Prepare Week 1 submission package

---

## How to Explain to Teacher

### Q: What dataset did you choose?
> "I chose the BRISC (BRain tumor Image Segmentation and Classification) dataset from the Scientific Data journal. It contains brain MRI scans for detecting and segmenting brain tumors."

### Q: Why this dataset?
> "This dataset is perfect because:
> 1. It's published in Scientific Data journal (meets requirement)
> 2. It's a healthcare/medical imaging dataset (brain MRI)
> 3. It supports all three tasks: classification, detection, and segmentation
> 4. It has 6,000 images with 4 classes (Glioma, Meningioma, Pituitary, No Tumor)
> 5. It already has segmentation masks, saving annotation time"

### Q: What did you do for Week 1?
> "For Week 1, I:
> 1. Researched and selected the BRISC dataset
> 2. Downloaded the dataset from Kaggle
> 3. Developed a custom annotation tool using PyQt5
> 4. Created the project structure
> 5. Prepared documentation"

### Q: What is the data about?
> "The dataset contains T1-weighted contrast-enhanced MRI scans of the brain. Each image is classified as one of four types: Glioma (brain cancer), Meningioma (brain lining tumor), Pituitary tumor, or Normal (no tumor). The images are from axial, sagittal, and coronal views."

### Q: What is the annotation tool?
> "I built a custom annotation tool using Python and PyQt5. It allows me to draw bounding boxes and polygons on medical images to mark tumor regions. The annotations can be exported in standard formats like COCO JSON and YOLO TXT."

---

## Project Timeline

| Week | Date Range | Tasks | Status |
|------|------------|-------|--------|
| Week 1 | 05-11 May | Dataset selection, cleaning, annotator, 20 annotations | IN PROGRESS |
| Week 2 | 12-18 May | Full annotation, classification training | PENDING |
| Week 3 | 19-25 May | Object detection training, mAP evaluation | PENDING |
| Week 4 | 26 May - 01 Jun | Segmentation, paper writing, video | PENDING |
| Week 5 | 02-08 Jun | Final submission, video recording | PENDING |

---

## Quick Reference

### Dataset Location
```
D:\UET\6th_semester\Computer Vision\CV_Project\data\
├── classification_task/    (5,000 training + 1,000 test images)
└── segmentation_task/     (3,933 images with masks)
```

### Key Files
```
CV_Project/
├── annotator/
│   └── medical_image_annotator.py    (Run: python annotator/medical_image_annotator.py)
├── docs/
│   ├── dataset_explained.md          (Detailed dataset info)
│   └── download_instructions.md      (Download guide)
├── memory.md                         (Project memory)
├── context.md                        (Current context)
└── README.md                        (This file)
```

### Run Annotation Tool
```bash
cd CV_Project
python annotator/medical_image_annotator.py
```

### Requirements
```
PyQt5>=5.15.0
Pillow>=9.0.0
numpy>=1.20.0
```

---

## Citation

If you use this dataset, cite:
```
@dataset{brisc2025,
  title={BRISC: Brain Tumor MRI Dataset for Segmentation and Classification},
  author={Fateh, A. et al.},
  year={2025},
  publisher={Kaggle / Scientific Data},
  journal={Scientific Data}
}
```

---

## Notes for Week 1 Evaluation

### What to Show Teacher:
1. **This README.md** - Explains dataset and Week 1 work
2. **Downloaded Dataset** - Show folder structure in Explorer
3. **Annotation Tool** - Run and demonstrate drawing boxes
4. **Sample Annotations** - 20 annotated images (pending)

### Key Points to Emphasize:
- Dataset is from **Scientific Data journal** (requirement met)
- Dataset is **healthcare/medical** (brain MRI)
- Custom **annotation tool developed** (PyQt5)
- Dataset supports **all 3 tasks** (classification, detection, segmentation)
