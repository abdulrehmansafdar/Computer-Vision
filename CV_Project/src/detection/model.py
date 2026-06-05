import numpy as np
from PIL import Image, ImageDraw, ImageFont


class DetectionModelWrapper:
    def __init__(self, model_path=None, conf_threshold=0.25):
        self.model = None
        self.model_path = model_path
        self.conf_threshold = conf_threshold
        self.class_names = ["glioma", "meningioma", "pituitary"]

    def load(self, model_path=None, conf_threshold=None):
        try:
            from ultralytics import YOLO
        except ImportError:
            raise ImportError("ultralytics not installed. Run: pip install ultralytics")

        path = model_path or self.model_path
        if conf_threshold:
            self.conf_threshold = conf_threshold

        if path and not path.exists():
            raise FileNotFoundError(f"Model not found: {path}")

        self.model = YOLO(str(path) if path else "yolov8n.pt")
        self.model_path = path
        return True

    def predict(self, image_source, conf_threshold=None):
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load() first.")

        conf = conf_threshold or self.conf_threshold
        results = self.model(image_source, conf=conf, verbose=False)
        return self._parse_results(results)

    def _parse_results(self, results):
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue

            for i in range(len(boxes)):
                x1, y1, x2, y2 = boxes.xyxy[i].tolist()
                conf = float(boxes.conf[i])
                cls_id = int(boxes.cls[i])
                cls_name = self.class_names[cls_id] if cls_id < len(self.class_names) else f"class_{cls_id}"

                detections.append({
                    "bbox": [int(x1), int(y1), int(x2), int(y2)],
                    "confidence": round(conf, 4),
                    "class_id": cls_id,
                    "class_name": cls_name,
                })

        return detections

    def draw_detections(self, image, detections, font_size=14):
        if isinstance(image, str):
            img = Image.open(image).convert("RGB")
        elif isinstance(image, Image.Image):
            img = image.copy()
        else:
            img = Image.fromarray(image)

        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except (OSError, IOError):
            font = ImageFont.load_default()

        COLORS = [
            (255, 50, 50),
            (50, 200, 50),
            (50, 100, 255),
        ]

        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            color = COLORS[det["class_id"] % len(COLORS)]

            draw.rectangle([x1, y1, x2, y2], outline=color, width=3)

            label = f"{det['class_name']} {det['confidence']:.2f}"
            text_bbox = draw.textbbox((0, 0), label, font=font)
            text_w = text_bbox[2] - text_bbox[0]
            text_h = text_bbox[3] - text_bbox[1]

            draw.rectangle(
                [x1, y1 - text_h - 4, x1 + text_w + 8, y1],
                fill=color,
            )
            draw.text(
                (x1 + 4, y1 - text_h - 2),
                label,
                fill=(255, 255, 255),
                font=font,
            )

        return img

    def summary(self):
        info = {
            "model_type": "YOLOv8",
            "model_path": str(self.model_path) if self.model_path else "pretrained (yolov8n.pt)",
            "classes": self.class_names,
            "num_classes": len(self.class_names),
            "conf_threshold": self.conf_threshold,
        }
        if self.model:
            info["loaded"] = True
        return info
