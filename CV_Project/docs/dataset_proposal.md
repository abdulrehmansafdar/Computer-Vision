# Dataset Proposal: Nasopharyngeal Carcinoma MRI Dataset

## 1. Dataset Selection

### Selected Dataset
**Primary Nasopharyngeal Carcinoma (NPC) MRI Dataset with Multi-Modalities Segmentation**

- **Published in**: Scientific Data (Nature)
- **DOI**: https://doi.org/10.5281/zenodo.13131827
- **Authors**: Li, Y., Chen, Q. & Chen, N.
- **Access**: https://zenodo.org/records/10900202

### Why This Dataset?

1. **Published in Scientific Data Journal** - Meets requirement for peer-reviewed medical imaging dataset
2. **Healthcare Application** - Nasopharyngeal carcinoma is a significant head/neck cancer
3. **Multi-Modal** - T1-weighted, T2-weighted, and contrast-enhanced T1 sequences
4. **Pre-annotated** - Existing segmentation masks available for validation
5. **Sufficient Size** - 277 patients provides adequate data for deep learning

---

## 2. Dataset Characteristics

| Attribute | Details |
|-----------|---------|
| Total Patients | 277 |
| MRI Sequences | T1-weighted, T2-weighted, CE-T1 |
| Total Scans | 831 (3 per patient) |
| Format | DICOM (images), NIfTI (segmentations) |
| Segmentation | Manual annotations by experienced radiologists |
| FIGO Types | 9 classification types (0-8 + hybrid) |
| License | CC BY 4.0 |

---

## 3. Project Scope

### Classification (Week 2)
- **Task**: Classify NPC into 9 FIGO types
- **Classes**: FIGO 0, 1, 2, 3, 4A, 4B, 4C, hybrid, unknown
- **Metric**: Accuracy, F1-score, confusion matrix

### Object Detection (Week 3)
- **Task**: Detect tumor regions with bounding boxes
- **Output**: Bounding boxes for tumor locations
- **Metric**: mAP@0.5, mAP@0.5:0.95

### Segmentation (Week 4)
- **Task**: Pixel-level tumor segmentation
- **Output**: Segmentation masks
- **Metric**: Dice coefficient, IoU, Hausdorff distance

---

## 4. Annotation Plan

### Custom Annotation Tool Features
1. **Bounding Box Tool** - For object detection annotations
2. **Polygon Tool** - For precise segmentation contours
3. **Brush Tool** - For mask refinement
4. **Multi-class Support** - Different colors for different tumor regions
5. **Export Formats**: COCO JSON, YOLO TXT, custom format

### Sample Annotations (Week 1 Deliverable)
- 20 images annotated using custom tool
- Mix of T1, T2, and CE-T1 sequences
- All 9 FIGO types represented

---

## 5. Data Preprocessing

### Steps
1. Download dataset from Zenodo
2. Convert DICOM to PNG/JPEG for easier processing
3. Organize by patient ID and sequence type
4. Create metadata CSV with patient info and FIGO classification
5. Split into train/val/test (70/15/15)

### Folder Structure
```
data/
├── raw/                 # Original DICOM/NIfTI files
├── processed/           # Converted PNG images
├── annotations/         # Annotation files (JSON)
│   ├── bbox/            # Bounding box annotations
│   └── mask/            # Segmentation masks
├── metadata.csv         # Patient information
└── split.json           # Train/val/test split
```

---

## 6. Expected Outcomes

| Week | Deliverable |
|------|-------------|
| Week 1 | Dataset proposal, annotation tool, 20 samples |
| Week 2 | Full annotated dataset, classification model |
| Week 3 | Detection model with mAP results |
| Week 4 | Segmentation model, research paper |
| Week 5 | Final submission package |

---

## 7. References

1. Li, Y., Chen, Q. & Chen, N. A dataset of primary nasopharyngeal carcinoma MRI with multi-modalities segmentation. Sci Data (2024). https://doi.org/10.1038/s41597-025-05815-x
