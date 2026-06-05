# CV Project Context

## Current Date
**05-06-2026 (Friday)**

## Calendar Timeline

| Week | Date Range | Due Date | Tasks |
|------|------------|----------|-------|
| Week 1 | 05-05-2026 to 11-05-2026 | 12-05-2026 (Monday) | Dataset selection, cleaning, annotator development, 20 sample annotations |
| Week 2 | 12-05-2026 to 18-05-2026 | 19-05-2026 (Monday) | Full annotation, classification training & metrics |
| Week 3 | 19-05-2026 to 25-05-2026 | 26-05-2026 (Monday) | Object detection training, testing, mAP results |
| Week 4 | 26-05-2026 to 01-06-2026 | 02-06-2026 (Monday) | Segmentation, evaluation, paper writing, video |
| Week 5 | 02-06-2026 to 08-06-2026 | 09-06-2026 (Monday) | Final evaluation, video recording, final package |

## Current Working Period
- **Today**: Friday, June 5, 2026
- **Week**: Week 5 (Day 4 of 7)
- **Days until Week 5 deadline**: 4 days

## Current Status: Week 3 & 4 IN PROGRESS
- [x] Dataset selection - DONE (BRISC Dataset)
- [x] Dataset download - DONE (Downloaded 15,591 files)
- [x] Project structure - DONE (Created directories)
- [x] Annotation tool - DONE (PyQt5 GUI created)
- [x] 20 sample annotations - DONE (Created 20 auto-annotations)
- [x] Week 1 submission - DONE
- [x] Classification training - DONE (ResNet50, 98.20% test accuracy)
- [x] Detection data preparation - DONE (Seg masks → YOLO bboxes)
- [x] Detection model wrapper - DONE (YOLOv8)
- [x] Detection web interface - DONE (Flask, port 5001, orange theme)
- [x] Detection Colab training - DONE (best_model.pt in outputs/detection/)
- [x] Segmentation data loader - DONE (Binary tumor segmentation)
- [x] Segmentation model - DONE (U-Net PyTorch)
- [x] Segmentation training script - DONE (BCE + Dice loss)
- [x] Segmentation evaluate script - DONE (Dice, IoU metrics)
- [x] Segmentation Colab notebook - DONE
- [x] Segmentation web interface - DONE (Flask, port 5002, purple theme)
- [ ] Segmentation Colab training - PENDING
- [ ] Research paper writing - PENDING
- [ ] Video demo - PENDING

## Phase Definitions
- **Plan Mode**: Read-only, present findings for review
- **Build Mode**: Execute work, create files, run commands
- **Analyze Mode**: Review code, suggest improvements (ask user before changes)

## Workflow Rules
1. Always check memory.md at start of session
2. If suggesting changes: present "like X but like Y" format
3. If user says "analyze": review full codebase then update memory
4. Run lint/typecheck after code changes when available

## Dataset Citation
```
Fateh, A. et al. (2025). BRISC: Annotated Dataset for Brain Tumor 
Segmentation and Classification. Scientific Data.
https://doi.org/10.1038/s41597-025-04707-4
```
