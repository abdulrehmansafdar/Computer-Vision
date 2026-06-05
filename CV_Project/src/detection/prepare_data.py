import os
import sys
import shutil
import random
from pathlib import Path
from PIL import Image
import numpy as np
from tqdm import tqdm

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

SEG_DIR = Path("data/segmentation_task")
DET_DIR = Path("data/detection_task")

CLASS_MAP = {
    "gl": 0,
    "me": 1,
    "pi": 2,
}
CLASS_NAMES = ["glioma", "meningioma", "pituitary"]

TRAIN_SPLIT = 0.85
VAL_SPLIT = 0.15


def mask_to_bbox(mask_array):
    ys, xs = np.where(mask_array > 0)
    if len(xs) == 0 or len(ys) == 0:
        return None
    x1, x2 = int(xs.min()), int(xs.max())
    y1, y2 = int(ys.min()), int(ys.max())
    return [x1, y1, x2, y2]


def bbox_to_yolo(bbox, img_w, img_h):
    x1, y1, x2, y2 = bbox
    x_center = ((x1 + x2) / 2) / img_w
    y_center = ((y1 + y2) / 2) / img_h
    w = (x2 - x1) / img_w
    h = (y2 - y1) / img_h
    return [x_center, y_center, w, h]


def prepare_dataset(split="train"):
    src_img_dir = SEG_DIR / split / "images"
    src_mask_dir = SEG_DIR / split / "masks"
    if not src_img_dir.exists():
        print(f"Source not found: {src_img_dir}")
        return []

    dest_img_dir = DET_DIR / "images" / split
    dest_label_dir = DET_DIR / "labels" / split
    dest_img_dir.mkdir(parents=True, exist_ok=True)
    dest_label_dir.mkdir(parents=True, exist_ok=True)

    image_files = sorted(src_img_dir.glob("*.jpg"))
    results = []

    for img_path in tqdm(image_files, desc=f"Processing {split}"):
        stem = img_path.stem
        mask_path = src_mask_dir / f"{stem}.png"

        if not mask_path.exists():
            continue

        parts = stem.split("_")
        class_code = parts[3]
        if class_code not in CLASS_MAP:
            continue

        class_id = CLASS_MAP[class_code]
        img = Image.open(img_path).convert("RGB")
        img_w, img_h = img.size
        mask = Image.open(mask_path).convert("L")
        mask_arr = np.array(mask)

        bbox = mask_to_bbox(mask_arr)
        if bbox is None:
            continue

        yolo_bbox = bbox_to_yolo(bbox, img_w, img_h)
        label_line = f"{class_id} " + " ".join(f"{v:.6f}" for v in yolo_bbox)

        shutil.copy2(img_path, dest_img_dir / img_path.name)
        label_path = dest_label_dir / f"{stem}.txt"
        with open(label_path, "w") as f:
            f.write(label_line + "\n")

        results.append({
            "image": img_path.name,
            "class_id": class_id,
            "class_name": CLASS_NAMES[class_id],
            "bbox": bbox,
            "yolo": yolo_bbox,
        })

    return results


def create_data_yaml():
    train_img_dir = DET_DIR / "images" / "train"
    val_img_dir = DET_DIR / "images" / "val"
    if not train_img_dir.exists():
        train_img_dir.mkdir(parents=True, exist_ok=True)
    if not val_img_dir.exists():
        val_img_dir.mkdir(parents=True, exist_ok=True)

    all_train_data = prepare_dataset("train")

    train_imgs = list((DET_DIR / "images" / "train").glob("*.jpg"))
    total = len(train_imgs)
    random.shuffle(train_imgs)
    val_count = max(1, int(total * VAL_SPLIT))
    val_imgs = train_imgs[:val_count]
    train_imgs = train_imgs[val_count:]

    val_img_dir2 = DET_DIR / "images" / "val"
    val_label_dir2 = DET_DIR / "labels" / "val"
    val_img_dir2.mkdir(parents=True, exist_ok=True)
    val_label_dir2.mkdir(parents=True, exist_ok=True)

    for img_path in val_imgs:
        stem = img_path.stem
        src_img = DET_DIR / "images" / "train" / img_path.name
        src_label = DET_DIR / "labels" / "train" / f"{stem}.txt"
        dst_img = val_img_dir2 / img_path.name
        dst_label = val_label_dir2 / f"{stem}.txt"
        shutil.move(str(src_img), str(dst_img))
        if src_label.exists():
            shutil.move(str(src_label), str(dst_label))

    test_data = prepare_dataset("test")
    test_img_dir = DET_DIR / "images" / "test"
    test_label_dir = DET_DIR / "labels" / "test"
    test_img_dir.mkdir(parents=True, exist_ok=True)
    test_label_dir.mkdir(parents=True, exist_ok=True)

    test_imgs = list((DET_DIR / "images" / "test").glob("*.jpg"))
    for img_path in test_imgs:
        stem = img_path.stem
        src_label = DET_DIR / "labels" / "test" / f"{stem}.txt"
        if src_label.exists():
            shutil.move(str(src_label), str(DET_DIR / "labels" / "test" / f"{stem}.txt"))

    yaml_content = f"""path: {DET_DIR.resolve().as_posix()}
train: images/train
val: images/val
test: images/test

nc: {len(CLASS_NAMES)}
names: {CLASS_NAMES}
"""
    yaml_path = DET_DIR / "dataset.yaml"
    with open(yaml_path, "w") as f:
        f.write(yaml_content)

    print("\n" + "=" * 60)
    print("Detection Dataset Summary")
    print("=" * 60)
    print(f"Classes: {CLASS_NAMES}")
    for split_name, split_dir in [("train", "train"), ("val", "val"), ("test", "test")]:
        img_count = len(list((DET_DIR / "images" / split_dir).glob("*.jpg")))
        label_count = len(list((DET_DIR / "labels" / split_dir).glob("*.txt")))
        print(f"  {split_name}: {img_count} images, {label_count} labels")
    print(f"Config: {yaml_path}")
    print("=" * 60)

    return yaml_path


if __name__ == "__main__":
    if DET_DIR.exists():
        shutil.rmtree(DET_DIR)
    create_data_yaml()
    print("\nDataset preparation complete!")
