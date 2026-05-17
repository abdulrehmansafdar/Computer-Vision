# Understanding Your CV Project Dataset Requirements

## What the Teacher Wants (Project Requirements)

### Dataset Requirements:
1. ✅ Must be **Healthcare/Medical imaging** dataset
2. ✅ Must be from **Data in Brief** or **Scientific Data** journal
3. ✅ Must be publicly available

### Project Tasks:
| Task | What You Do | Output |
|------|------------|--------|
| **Classification** | Identify what disease/type is in image | "This is Glioma tumor" |
| **Object Detection** | Find WHERE the disease is | Bounding boxes around tumors |
| **Segmentation** | Pixel-level mask of disease | Exact tumor outline |
| **Paper** | Document everything | Research paper submission |

---

## BRISC Dataset Explained

### What is BRISC?
**BRISC = BRain tumor Image Segmentation and Classification**

### What Does It Contain?

```
BRISC Dataset Structure:
├── Training Set (5,000 images)
│   ├── glioma/        (1,250 images)
│   ├── meningioma/    (1,250 images)  
│   ├── pituitary/     (1,250 images)
│   └── no_tumor/      (1,250 images)
│
├── Test Set (1,000 images)
│   ├── glioma/
│   ├── meningioma/
│   ├── pituitary/
│   └── no_tumor/
│
├── Segmentation Masks (4,793 images with masks)
│   └── Each image has a corresponding PNG mask
│
└── Metadata
    ├── manifest.csv
    └── manifest.json
```

### Image Types:
- **Format**: JPEG images
- **Modality**: T1-weighted Contrast-Enhanced MRI
- **Views**: Axial, Sagittal, Coronal slices
- **Size**: 256x256 or 512x512 pixels

### Classes (4 Types):
| Class | Description | Example |
|-------|-------------|---------|
| **Glioma** | Cancer starting in brain cells | Most common primary brain tumor |
| **Meningioma** | Tumor in brain lining | Usually benign |
| **Pituitary** | Pituitary gland tumor | Hormone-related |
| **No Tumor** | Normal brain scan | Healthy tissue |

---

## How This Dataset Fits Your Tasks

### Week 1: Dataset Selection & Annotation Tool
```
Task: Download BRISC dataset
Deliverable: 20 sample annotations using your custom annotator
```

### Week 2: Classification Task
```
Task: Train model to classify brain tumor type
Input: Brain MRI image
Output: "This is [Glioma/Meningioma/Pituitary/No Tumor]"

Method: Use CNN/ResNet to classify images
Metric: Accuracy, F1-score, Confusion Matrix
```

### Week 3: Object Detection Task
```
Task: Detect and locate tumors with bounding boxes
Input: Brain MRI image
Output: Bounding box around tumor(s)

Method: Use YOLO/RT-DETR to find tumors
Metric: mAP@0.5, mAP@0.5:0.95
```

### Week 4: Segmentation Task
```
Task: Pixel-level tumor segmentation
Input: Brain MRI image
Output: Mask showing exact tumor pixels

Method: Use U-Net/SAM to segment tumors
Metric: Dice Score, IoU
```

---

## How to Answer Teacher's Questions

### Q: "What dataset did you choose?"
**Answer:** "I chose the BRISC Brain Tumor Dataset from Zenodo, published in Scientific Data journal. It contains 6,000 brain MRI scans classified into 4 categories: Glioma, Meningioma, Pituitary tumor, and Normal (no tumor)."

### Q: "Why this dataset?"
**Answer:** "This dataset is perfect because:
1. It's from Scientific Data journal (meets requirement)
2. It supports all 3 tasks: classification, detection, and segmentation
3. It's pre-annotated with tumor masks
4. It's manageable in size (~500MB)"

### Q: "How will you use it?"
**Answer:** 
- **Week 1**: Develop custom annotation tool, annotate 20 samples
- **Week 2**: Train classification model (ResNet/ViT)
- **Week 3**: Train detection model (YOLO/RT-DETR) for bounding boxes
- **Week 4**: Train segmentation model (U-Net) for pixel-level masks

### Q: "What format is the data?"
**Answer:** "The dataset contains JPEG images (256x256) with corresponding PNG segmentation masks. Images are T1-weighted contrast-enhanced MRI scans in axial, sagittal, and coronal planes."

---

## Alternative Datasets (If BRISC unavailable)

### Brain Tumor MRI (Simpler - Classification only)
- **URL**: https://zenodo.org/records/12735702
- **Size**: 155.8 MB
- **Classes**: 4 (same as BRISC)
- **Issue**: No segmentation masks (you'd create them)

### BreastDCEDL (Breast Cancer - Larger)
- **URL**: https://zenodo.org/records/15627233
- **Size**: ~12 GB
- **Patients**: 2,070
- **Content**: DCE-MRI with tumor segmentations

---

## Summary

| Your Question | Answer |
|---------------|--------|
| What is the dataset? | Brain tumor MRI scans |
| How many images? | 6,000 images |
| How many classes? | 4 types of brain conditions |
| What format? | JPEG images + PNG masks |
| Is it medical? | Yes - MRI brain scans |
| From where? | Scientific Data journal (Zenodo) |
| What tasks? | Classification, Detection, Segmentation |
