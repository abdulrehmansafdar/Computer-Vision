import os
import sys
import json
import torch
import numpy as np
from pathlib import Path
from flask import Flask, request, jsonify, render_template
from PIL import Image
import io
import base64

# Add project root to path
project_root = Path(__file__).resolve().parent.parent.parent.parent
sys.path.append(str(project_root))

from src.classification.model import BrainTumorClassifier

app = Flask(__name__,
    static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static'),
    template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max upload

# Device
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Model paths
MODEL_PATH = os.path.join(project_root, "outputs", "classification", "best_model.pth")

# Global model and checkpoint
model = None
checkpoint = None
classes = None

# Image preprocessing transforms (same as training)
from torchvision import transforms

transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


def load_model():
    """Load the trained model"""
    global model, checkpoint, classes
    
    if not os.path.exists(MODEL_PATH):
        return False, f"Model not found at {MODEL_PATH}"
    
    try:
        checkpoint = torch.load(MODEL_PATH, map_location=DEVICE)
        classes = checkpoint["classes"]
        
        model = BrainTumorClassifier(
            num_classes=len(classes),
            model_name=checkpoint["model_name"]
        )
        
        # Handle state dict loading - convert keys if necessary
        state_dict = checkpoint["model_state_dict"]
        
        # Check if keys have "backbone." prefix
        has_backbone_prefix = any(k.startswith("backbone.") for k in state_dict.keys())
        model_expects_backbone = any(k.startswith("backbone.") for k in model.state_dict().keys())
        
        # If saved without prefix but model expects it, add prefix
        if not has_backbone_prefix and model_expects_backbone:
            new_state_dict = {}
            for k, v in state_dict.items():
                new_state_dict[f"backbone.{k}"] = v
            state_dict = new_state_dict
        
        # If saved with prefix but model doesn't expect it, remove prefix
        elif has_backbone_prefix and not model_expects_backbone:
            new_state_dict = {}
            for k, v in state_dict.items():
                if k.startswith("backbone."):
                    new_state_dict[k.replace("backbone.", "")] = v
                else:
                    new_state_dict[k] = v
            state_dict = new_state_dict
        
        model.load_state_dict(state_dict)
        model = model.to(DEVICE)
        model.eval()
        
        return True, f"Model loaded successfully. Classes: {classes}"
    except Exception as e:
        return False, f"Error loading model: {str(e)}"


def predict_image(image_path=None, image_bytes=None):
    """Predict tumor class for a given image"""
    if model is None:
        return None, "Model not loaded"
    
    try:
        # Load image
        if image_path:
            img = Image.open(image_path).convert('RGB')
        elif image_bytes:
            img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        else:
            return None, "No image provided"
        
        # Apply transforms
        img_tensor = transform(img).unsqueeze(0).to(DEVICE)
        
        # Make prediction
        with torch.no_grad():
            outputs = model(img_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            predicted_class_idx = torch.argmax(probabilities, dim=1).item()
            confidence = probabilities[0, predicted_class_idx].item()
        
        predicted_class = classes[predicted_class_idx]
        
        # Get all class probabilities
        all_probs = {classes[i]: float(probabilities[0, i].item()) for i in range(len(classes))}
        
        return {
            'predicted_class': predicted_class,
            'confidence': float(confidence),
            'all_probabilities': all_probs,
            'class_index': predicted_class_idx
        }, None
        
    except Exception as e:
        return None, f"Error during prediction: {str(e)}"


@app.route('/')
def index():
    """Serve the main interface"""
    return render_template('index.html')


@app.route('/api/model-info')
def model_info():
    """Get model information"""
    if model is None:
        return jsonify({
            'loaded': False,
            'message': 'Model not loaded',
            'device': str(DEVICE)
        })
    
    return jsonify({
        'loaded': True,
        'classes': classes,
        'model_name': checkpoint['model_name'],
        'device': str(DEVICE),
        'val_accuracy': checkpoint.get('val_accuracy', 'N/A'),
        'epoch': checkpoint.get('epoch', 'N/A')
    })


@app.route('/api/predict', methods=['POST'])
def predict():
    """Predict tumor class from uploaded image"""
    
    if model is None:
        return jsonify({'error': 'Model not loaded'}), 500
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
        return jsonify({'error': 'Invalid image format. Use JPG, PNG, or BMP'}), 400
    
    # Read image bytes
    image_bytes = file.read()
    
    # Make prediction
    result, error = predict_image(image_bytes=image_bytes)
    
    if error:
        return jsonify({'error': error}), 500
    
    # Encode image for display
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
    
    return jsonify({
        'success': True,
        'filename': file.filename,
        'image': image_b64,
        'prediction': result['predicted_class'],
        'confidence': f"{result['confidence']*100:.2f}%",
        'all_probabilities': {k: f"{v*100:.2f}%" for k, v in result['all_probabilities'].items()},
        'model_info': {
            'model_name': checkpoint['model_name'],
            'epoch': checkpoint.get('epoch', 'N/A'),
            'val_accuracy': f"{checkpoint.get('val_accuracy', 0)*100:.2f}%"
        }
    })


@app.route('/api/test-samples')
def test_samples():
    """Get available test samples"""
    test_dir = os.path.join(project_root, 'data', 'classification_task', 'test')
    samples = {}
    
    if os.path.exists(test_dir):
        for class_name in os.listdir(test_dir):
            class_path = os.path.join(test_dir, class_name)
            if os.path.isdir(class_path):
                images = [f for f in os.listdir(class_path) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]
                samples[class_name] = len(images)
    
    return jsonify({
        'test_samples': samples,
        'test_dir': test_dir
    })


if __name__ == '__main__':
    print(f"Using device: {DEVICE}")
    success, message = load_model()
    print(message)
    
    if success:
        print("\n✓ Model loaded successfully!")
        print(f"Classes: {classes}")
        print(f"Model will run on: {DEVICE}")
        print("\nStarting Flask app on http://127.0.0.1:5000")
        app.run(debug=True, host='127.0.0.1', port=5000)
    else:
        print(f"\n✗ Failed to load model: {message}")
        print("Please make sure you have trained the model first (run src/classification/train.py)")
