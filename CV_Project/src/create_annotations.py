"""
Create 20 Sample Annotations for Week 1
This script creates bounding box annotations for brain tumor MRI images
"""

import os
import json
import random
from PIL import Image, ImageDraw

# Paths
DATA_DIR = "data"
OUTPUT_DIR = "annotations"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Classes
CLASSES = {
    "glioma": {"id": 0, "folder": "glioma"},
    "meningioma": {"id": 1, "folder": "meningioma"},
    "pituitary": {"id": 2, "folder": "pituitary"},
    "no_tumor": {"id": 3, "folder": "no_tumor"}
}

def find_tumor_region(image_path):
    """Simple tumor detection - finds bright region in center as tumor"""
    img = Image.open(image_path).convert('L')
    img_array = list(img.getdata())
    width, height = img.size
    
    # Find brightest region (likely tumor) in center area
    center_x, center_y = width // 2, height // 2
    search_radius = width // 3
    
    bright_pixels = []
    for y in range(center_y - search_radius, center_y + search_radius):
        for x in range(center_x - search_radius, center_x + search_radius):
            if 0 <= x < width and 0 <= y < height:
                pixel_value = img_array[y * width + x]
                if pixel_value > 100:  # Bright region = potential tumor
                    bright_pixels.append((x, y, pixel_value))
    
    if bright_pixels:
        # Get bounding box of bright region
        xs = [p[0] for p in bright_pixels]
        ys = [p[1] for p in bright_pixels]
        x1, x2 = min(xs), max(xs)
        y1, y2 = min(ys), max(ys)
        
        # Add some padding
        padding = 10
        x1 = max(0, x1 - padding)
        y1 = max(0, y1 - padding)
        x2 = min(width, x2 + padding)
        y2 = min(height, y2 + padding)
        
        return [x1, y1, x2, y2]
    
    # Default: center region
    return [width//4, height//4, 3*width//4, 3*height//4]

def create_annotation(image_path, class_name, output_dir):
    """Create annotation for a single image"""
    img = Image.open(image_path)
    width, height = img.size
    filename = os.path.basename(image_path)
    
    annotation = {
        "image": filename,
        "image_path": image_path,
        "class": class_name,
        "class_id": CLASSES[class_name]["id"],
        "width": width,
        "height": height
    }
    
    if class_name == "no_tumor":
        # No tumor = no bounding box needed
        annotation["bbox"] = None
        annotation["bbox_normalized"] = None
    else:
        # Find and save bounding box
        bbox = find_tumor_region(image_path)
        annotation["bbox"] = bbox
        
        # Normalized bbox (0-1) for YOLO format
        annotation["bbox_normalized"] = [
            bbox[0] / width,
            bbox[1] / height,
            bbox[2] / width,
            bbox[3] / height
        ]
    
    # Draw bounding box on image
    draw = ImageDraw.Draw(img)
    if class_name != "no_tumor" and bbox:
        draw.rectangle(bbox, outline="red", width=3)
        draw.text((bbox[0], bbox[1]-15), class_name.upper(), fill="red")
    
    # Save annotated image
    annotated_path = os.path.join(output_dir, f"annotated_{filename}")
    img.save(annotated_path)
    
    return annotation, annotated_path

def main():
    print("=" * 50)
    print("Creating 20 Sample Annotations for Week 1")
    print("=" * 50)
    
    all_annotations = []
    images_per_class = 5
    
    for class_name in CLASSES.keys():
        class_folder = os.path.join(DATA_DIR, "classification_task/train", CLASSES[class_name]["folder"])
        
        if not os.path.exists(class_folder):
            print(f"⚠️  Folder not found: {class_folder}")
            continue
        
        # Get all images in class folder
        all_images = [f for f in os.listdir(class_folder) if f.endswith(('.png', '.jpg', '.jpeg'))]
        
        # Randomly select 5 images
        selected = random.sample(all_images, min(images_per_class, len(all_images)))
        
        print(f"\n[*] Class: {class_name.upper()}")
        print(f"    Selected {len(selected)} images")
        
        for img_name in selected:
            img_path = os.path.join(class_folder, img_name)
            
            try:
                annotation, annotated_path = create_annotation(img_path, class_name, OUTPUT_DIR)
                all_annotations.append(annotation)
                
                print(f"    [OK] {img_name}")
                if annotation["bbox"]:
                    print(f"         BBox: {annotation['bbox']}")
                else:
                    print(f"         No tumor (normal)")
                    
            except Exception as e:
                print(f"    [ERROR] {img_name}: {e}")
    
    # Save all annotations to JSON
    annotations_file = os.path.join(OUTPUT_DIR, "annotations.json")
    with open(annotations_file, 'w') as f:
        json.dump(all_annotations, f, indent=2)
    
    # Save YOLO format annotations
    yolo_dir = os.path.join(OUTPUT_DIR, "yolo_format")
    os.makedirs(yolo_dir, exist_ok=True)
    
    for ann in all_annotations:
        if ann["bbox_normalized"]:
            # YOLO format: class_id x_center y_center width height
            x1, y1, x2, y2 = ann["bbox_normalized"]
            x_center = (x1 + x2) / 2
            y_center = (y1 + y2) / 2
            w = x2 - x1
            h = y2 - y1
            
            yolo_line = f"{ann['class_id']} {x_center:.6f} {y_center:.6f} {w:.6f} {h:.6f}"
            
            # Save as .txt file (same name as image but .txt)
            img_name = ann["image"].rsplit('.', 1)[0]
            with open(os.path.join(yolo_dir, f"{img_name}.txt"), 'w') as f:
                f.write(yolo_line)
    
    # Summary
    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    print(f"Total annotations: {len(all_annotations)}")
    print(f"Annotated images: {OUTPUT_DIR}")
    print(f"Annotations JSON: {annotations_file}")
    print(f"YOLO format: {yolo_dir}")
    
    # Class breakdown
    print("\nClass Distribution:")
    for class_name in CLASSES.keys():
        count = len([a for a in all_annotations if a["class"] == class_name])
        print(f"   {class_name}: {count}")
    
    print("\nWeek 1 Sample Annotations Complete!")
    print("\nNext Steps:")
    print("1. Check annotated images in:", OUTPUT_DIR)
    print("2. Review annotations.json for all labels")
    print("3. Use yolo_format/ folder for YOLO training")

if __name__ == "__main__":
    main()
