import os
import sys
import json
import io
import base64
from pathlib import Path
from flask import Flask, request, jsonify, render_template
from PIL import Image

project_root = Path(__file__).resolve().parent.parent.parent.parent
sys.path.append(str(project_root))

app = Flask(__name__,
    static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static'),
    template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

MODEL_PATH = os.path.join(project_root, "outputs", "detection", "best_model.pt")
detector = None


def load_model():
    global detector
    try:
        from src.detection.model import DetectionModelWrapper
        detector = DetectionModelWrapper()
        path = Path(MODEL_PATH)
        if path.exists():
            detector.load(model_path=path)
            return True, f"Loaded: {MODEL_PATH}"
        else:
            detector.load()
            return True, "Using pretrained YOLOv8n (no fine-tuned model found)"
    except Exception as e:
        return False, str(e)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/model-info')
def model_info():
    if detector is None or detector.model is None:
        return jsonify({'loaded': False})
    info = detector.summary()
    return jsonify(info)


@app.route('/api/predict', methods=['POST'])
def predict():
    if detector is None or detector.model is None:
        return jsonify({'error': 'Model not loaded'}), 500

    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    image_bytes = file.read()
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    except Exception:
        return jsonify({'error': 'Invalid image'}), 400

    detections = detector.predict(img)

    img_with_boxes = detector.draw_detections(img, detections)
    buf = io.BytesIO()
    img_with_boxes.save(buf, format='PNG')
    buf.seek(0)
    result_b64 = base64.b64encode(buf.read()).decode('utf-8')

    return jsonify({
        'success': True,
        'filename': file.filename,
        'image': result_b64,
        'detections': detections,
        'num_detections': len(detections),
        'classes_found': list(set(d['class_name'] for d in detections)),
    })


if __name__ == '__main__':
    success, msg = load_model()
    print(f"[Detection] {msg}")
    if success:
        print("\nStarting detection demo at http://127.0.0.1:5001")
        app.run(debug=True, host='127.0.0.1', port=5001)
    else:
        print(f"[ERROR] {msg}")
