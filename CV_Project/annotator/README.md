# Medical Image Annotation Tool

## Requirements
```
PyQt5>=5.15.0
Pillow>=9.0.0
numpy>=1.20.0
```

## Installation
```bash
pip install PyQt5 Pillow numpy
```

## Usage
```bash
python medical_image_annotator.py
```

## Features

### Tools
1. **Bounding Box** - Draw rectangular regions for object detection
2. **Polygon** - Draw custom shapes for precise segmentation
3. **Brush** - Paint brush strokes for mask creation
4. **Pan** - Navigate/pan around zoomed images

### Classes
- 0: Tumor
- 1: Edema
- 2: Necrotic Core
- 3: Enhancing Tumor
- 4: Background
- 5: Normal Tissue
- 6: Lymph Node
- 7: Vessel
- 8: Other

### Export Formats
- **COCO JSON** - Standard object detection format
- **YOLO TXT** - YOLO format bounding boxes
- **Custom JSON** - Full annotation data with metadata

### Keyboard Shortcuts
| Shortcut | Action |
|----------|--------|
| Ctrl+O | Load single image |
| Ctrl+Shift+O | Load folder |
| Ctrl+S | Export annotations |
| Ctrl+Z | Undo |
| Ctrl++ | Zoom in |
| Ctrl+- | Zoom out |
| Ctrl+0 | Reset zoom |

### Mouse Controls
- **Left Click + Drag**: Draw annotation
- **Scroll Wheel**: Navigate (when not in pan mode)
- **Ctrl + Scroll**: Zoom in/out
