"""
Detection Training - Intended for Google Colab (GPU).
Run the notebook notebooks/detection_training.ipynb instead.
This script serves as reference for the training pipeline.
"""


def train_detection_model(
    data_yaml="data/detection_task/dataset.yaml",
    model_name="yolov8n.pt",
    epochs=50,
    imgsz=512,
    batch_size=16,
    lr=0.001,
    device="cuda",
    project="outputs/detection",
    name="train_run",
    patience=15,
):
    try:
        from ultralytics import YOLO
    except ImportError:
        raise ImportError("ultralytics not installed. Run: pip install ultralytics")

    model = YOLO(model_name)

    results = model.train(
        data=data_yaml,
        epochs=epochs,
        imgsz=imgsz,
        batch=batch_size,
        lr0=lr,
        device=device,
        project=project,
        name=name,
        patience=patience,
        save=True,
        save_period=5,
        exist_ok=True,
        pretrained=True,
        optimizer="AdamW",
        amp=True,
    )

    print(f"\nTraining complete. Best model saved in {project}/{name}/weights/best.pt")
    return results


if __name__ == "__main__":
    print("=" * 60)
    print("Detection Training Script")
    print("=" * 60)
    print("\nTraining requires GPU. Use:")
    print("  notebooks/detection_training.ipynb")
    print("\nOr run directly on Colab with:")
    print("  python src/detection/train.py")
    print("=" * 60)
