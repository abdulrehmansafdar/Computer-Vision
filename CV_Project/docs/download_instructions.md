# Dataset Download Instructions

## Week 1 Required: Download one of these datasets

---

# BRAIN TUMOR DATASETS (Recommended)

## ⭐ BEST OPTION 1: BRISC Brain Tumor Dataset
**Classification + Segmentation - Perfect for all 3 tasks!**

| Attribute | Details |
|-----------|---------|
| **Download URL** | https://zenodo.org/records/17524350 |
| **Alternative** | https://www.kaggle.com/datasets/briscdataset/brisc2025 |
| **Size** | ~500 MB - 1 GB |
| **Format** | JPEG + PNG masks |
| **Images** | 6,000 MRI scans |
| **Classes** | 4 (Glioma, Meningioma, Pituitary, No Tumor) |
| **Publication** | Sci Data / Nature |

**Why this dataset:**
- Ready for CLASSIFICATION (4 classes)
- Ready for SEGMENTATION (4,793 masks)
- Ready for DETECTION (bounding boxes from masks)
- Published in Scientific Data journal
- Small enough to download quickly

---

## ⭐ BEST OPTION 2: Brain Tumor MRI Dataset
**Classification - Quick start option**

| Attribute | Details |
|-----------|---------|
| **Download URL** | https://zenodo.org/records/12735702 |
| **Size** | 155.8 MB |
| **Format** | JPEG |
| **Images** | 7,022 MRI scans |
| **Classes** | 4 (Glioma, Meningioma, Pituitary, No Tumor) |

---

## OPTION 3: BraTS Meningioma Dataset (Scientific Data)
**Segmentation focus - Advanced**

| Attribute | Details |
|-----------|---------|
| **Download URL** | https://www.synapse.org (Synapse access required) |
| **Size** | Large |
| **Patients** | 1,141 |
| **Content** | T1, T2, T1ce, FLAIR + segmentations |
| **Publication** | Sci Data 11, 496 (2024) |

---

# BREAST CANCER DATASETS

## OPTION 4: BreastDCEDL Dataset (Scientific Data)
**Breast Cancer DCE-MRI - Large scale**

| Attribute | Details |
|-----------|---------|
| **Download URL** | https://zenodo.org/records/15627233 |
| **Size** | ~12 GB (or smaller subset available) |
| **Format** | NIfTI |
| **Patients** | 2,070 |
| **Content** | Pre-contrast, post-contrast MRI + tumor segmentations |
| **Publication** | Sci Data 12, 453 (2025) |

---

## OPTION 5: Mammo-MX Mammography Dataset

| Attribute | Details |
|-----------|---------|
| **Download URL** | https://zenodo.org/records/17740027 |
| **Content** | X-ray mammography |
| **Format** | DICOM |

---

# ORIGINAL OPTIONS

## OPTION 6: ProstateZones Dataset (Scientific Data)

| Attribute | Details |
|-----------|---------|
| **Download URL** | https://zenodo.org/records/10718469 |
| **Size** | ~4.5 MB |
| **Patients** | 200 |

---

## Quick Download Commands

### Using curl (Windows PowerShell):
```powershell
# ProstateZones (recommended)
Invoke-WebRequest -Uri "https://zenodo.org/records/10718469/files/ProstateZones.zip" -OutFile "CV_Project/data/raw/ProstateZones.zip"

# Multi-modality dataset
Invoke-WebRequest -Uri "https://zenodo.org/records/13932977/files/data.zip" -OutFile "CV_Project/data/raw/medical_data.zip"
```

### Manual Download:
1. Open browser to the download URL
2. Click "Download" button
3. Save ZIP file to `CV_Project/data/raw/`
4. Extract

---

## After Downloading

Once you download any dataset, tell me the file location and I'll:
1. Analyze the data structure
2. Create preprocessing pipeline
3. Setup annotation workflow
4. Prepare for Week 1 deliverables

---

## Current Sample Data
I've already created 5 synthetic sample images in `CV_Project/data/samples/` for initial testing of the annotation tool.
