import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))


def evaluate_detection(
    model_path="outputs/detection/best_model.pt",
    data_yaml="data/detection_task/dataset.yaml",
    conf_threshold=0.001,
    iou_threshold=0.6,
    batch_size=16,
    imgsz=512,
    device="cuda",
    output_dir="outputs/detection",
):
    try:
        from ultralytics import YOLO
    except ImportError:
        raise ImportError("ultralytics not installed. Run: pip install ultralytics")

    model = YOLO(model_path)

    results = model.val(
        data=data_yaml,
        conf=conf_threshold,
        iou=iou_threshold,
        batch=batch_size,
        imgsz=imgsz,
        device=device,
        project=str(Path(output_dir).parent),
        name=Path(output_dir).name,
        exist_ok=True,
        plots=True,
    )

    metrics = {
        "map50": float(results.box.map50),
        "map50_95": float(results.box.map),
        "precision": float(results.box.mp),
        "recall": float(results.box.mr),
        "f1": float(results.box.f1),
        "class_metrics": {},
    }

    if hasattr(results.box, "ap_class_index") and hasattr(results.box, "ap"):
        class_names = ["glioma", "meningioma", "pituitary"]
        for i, cls_id in enumerate(results.box.ap_class_index):
            if cls_id < len(class_names):
                metrics["class_metrics"][class_names[cls_id]] = {
                    "map50": float(results.box.ap[i][0]),
                    "precision": float(results.box.p[i]),
                    "recall": float(results.box.r[i]),
                }

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    metrics_path = output_dir / "detection_results.json"
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)

    print("\n" + "=" * 60)
    print("Detection Evaluation Results")
    print("=" * 60)
    print(f"mAP@0.5:     {metrics['map50']:.4f}")
    print(f"mAP@0.5:0.95: {metrics['map50_95']:.4f}")
    print(f"Precision:   {metrics['precision']:.4f}")
    print(f"Recall:      {metrics['recall']:.4f}")
    print(f"F1 Score:    {metrics['f1']:.4f}")

    if metrics["class_metrics"]:
        print("\nPer-Class mAP@0.5:")
        for cls_name, cls_met in metrics["class_metrics"].items():
            print(f"  {cls_name}: {cls_met['map50']:.4f}")

    print(f"\nResults saved to: {metrics_path}")
    print("=" * 60)

    return metrics


if __name__ == "__main__":
    print("Detection Evaluation")
   
    evaluate_detection()
    print("  python src/detection/evaluate.py")
