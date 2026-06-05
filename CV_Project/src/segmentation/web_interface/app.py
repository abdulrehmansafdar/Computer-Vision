import os
import sys
import io
import base64
from pathlib import Path
from flask import Flask, request, jsonify, render_template
from PIL import Image
import torch
import numpy as np

project_root = Path(__file__).resolve().parent.parent.parent.parent
sys.path.append(str(project_root))

app = Flask(__name__,
    static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static'),
    template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

MODEL_PATH = os.path.join(project_root, "outputs", "segmentation", "best_model.pth")
model = None
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


def load_model():
    global model
    try:
        sys.path.append(str(project_root))
        from src.segmentation.model import get_model
        model = get_model(num_classes=1, base_filters=64)
        path = Path(MODEL_PATH)
        if path.exists():
            checkpoint = torch.load(path, map_location=device)
            model.load_state_dict(checkpoint['model_state_dict'])
            model = model.to(device).eval()
            return True, f"Loaded: {MODEL_PATH}"
        else:
            return False, f"Model not found: {MODEL_PATH}"
    except Exception as e:
        return False, str(e)


def preprocess_image(img):
    from torchvision import transforms
    transform = transforms.Compose([
        transforms.Resize((512, 512)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])
    return transform(img).unsqueeze(0).to(device)


def overlay_mask(original_img, pred_mask, alpha=0.5):
    orig = original_img.resize((512, 512))
    orig_np = np.array(orig.convert('RGB'), dtype=np.float32)
    overlay = orig_np.copy()
    mask_np = (pred_mask * 255).astype(np.uint8)
    mask_rgb = np.stack([mask_np, np.zeros_like(mask_np), np.zeros_like(mask_np)], axis=-1)
    overlay = overlay * (1 - alpha) + mask_rgb * alpha
    overlay = np.clip(overlay, 0, 255).astype(np.uint8)
    return Image.fromarray(overlay)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/model-info')
def model_info():
    if model is None:
        return jsonify({'loaded': False})
    total = sum(p.numel() for p in model.parameters())
    return jsonify({
        'loaded': True,
        'model_type': 'U-Net',
        'params': f'{total:,}',
        'device': str(device),
    })


@app.route('/api/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({'error': 'Model not loaded'}), 500

    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    try:
        img = Image.open(io.BytesIO(file.read())).convert('RGB')
    except Exception:
        return jsonify({'error': 'Invalid image'}), 400

    with torch.no_grad():
        tensor = preprocess_image(img)
        output = model(tensor)
        prob = torch.sigmoid(output)
        pred_mask = (prob > 0.5).float()

    mask_np = pred_mask[0, 0].cpu().numpy()
    tumor_pixels = int(mask_np.sum())
    total_pixels = mask_np.size
    tumor_area_pct = round(tumor_pixels / total_pixels * 100, 2)

    overlayed = overlay_mask(img, mask_np)
    buf = io.BytesIO()
    overlayed.save(buf, format='PNG')
    buf.seek(0)
    result_b64 = base64.b64encode(buf.read()).decode('utf-8')

    mask_only = Image.fromarray((mask_np * 255).astype(np.uint8))
    buf2 = io.BytesIO()
    mask_only.save(buf2, format='PNG')
    buf2.seek(0)
    mask_b64 = base64.b64encode(buf2.read()).decode('utf-8')

    return jsonify({
        'success': True,
        'filename': file.filename,
        'overlay': result_b64,
        'mask': mask_b64,
        'tumor_area_pct': tumor_area_pct,
        'tumor_pixels': tumor_pixels,
    })


if __name__ == '__main__':
    success, msg = load_model()
    print(f"[Segmentation] {msg}")
    if success:
        print("\nStarting segmentation demo at http://127.0.0.1:5002")
        app.run(debug=True, host='127.0.0.1', port=5002)
    else:
        print(f"[ERROR] {msg}")
