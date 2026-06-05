# Brain Tumor Classification Web Interface

A web-based demonstration interface for the Brain Tumor Classification model. Upload medical images and get instant predictions with confidence scores.

## Features

✅ **Drag & Drop Upload** - Easy image upload interface
✅ **Real-time Predictions** - Get instant classification results
✅ **Confidence Scores** - View prediction confidence for all classes
✅ **Probability Distribution** - Visual representation of model confidence
✅ **Model Information** - Display trained model metrics
✅ **Test Samples Info** - Shows available test samples by class
✅ **Responsive Design** - Works on desktop and mobile devices

## Requirements

- Python 3.8+
- Flask
- PyTorch
- Torchvision
- PIL (Pillow)

All dependencies are listed in the main `requirements.txt`

## Installation

1. Make sure you have trained the model first:
   ```bash
   python src/classification/train.py
   ```

2. The trained model should be at: `outputs/classification/best_model.pth`

3. Install Flask if not already installed:
   ```bash
   pip install flask
   ```

## Usage

### Option 1: Run directly from project root

```bash
python src/classification/web_interface/app.py
```

### Option 2: Run with specific Python interpreter

If you're using a specific environment (conda, venv, etc.):

```bash
# With conda
conda activate <your_env>
python src/classification/web_interface/app.py

# With venv
venv\Scripts\activate
python src/classification/web_interface/app.py
```

## Accessing the Interface

Once the Flask app is running, open your browser and navigate to:

```
http://127.0.0.1:5000
```

## How to Use

1. **Check Model Status**: The model info panel will show:
   - Model architecture (ResNet50, EfficientNet, etc.)
   - Number of classes
   - Validation accuracy achieved
   - Device used (CPU or GPU)

2. **Upload an Image**:
   - Click on the upload area or drag-and-drop a medical image
   - Supported formats: JPG, PNG, BMP
   - Image will be preprocessed and resized to 256x256

3. **Get Predictions**:
   - Click "Predict" button
   - Wait for model inference
   - View results:
     - Predicted tumor class
     - Confidence percentage
     - Probability for all classes
     - Original image

4. **Test Different Images**:
   - Click "Upload Another Image" to test another sample

## Available Classes

The model predicts one of four brain tumor classes:
- **Glioma** - A type of brain tumor
- **Meningioma** - A tumor of the protective membranes
- **Pituitary** - A tumor of the pituitary gland
- **No Tumor** - Negative case (no tumor detected)

## Project Structure

```
src/classification/web_interface/
├── app.py                          # Flask application
├── static/
│   ├── style.css                   # UI styling
│   └── app.js                      # Frontend JavaScript
├── templates/
│   └── index.html                  # HTML interface
└── README.md                       # This file
```

## API Endpoints

- **GET `/`** - Serve main interface
- **GET `/api/model-info`** - Get model information
- **POST `/api/predict`** - Make prediction on uploaded image
- **GET `/api/test-samples`** - Get available test samples

## Tips for Professor Demo

1. **Before Demo**: 
   - Make sure model is trained: `python src/classification/train.py`
   - Test the interface with a sample image first

2. **During Demo**:
   - Start the app a few seconds before demo
   - Use images from `data/classification_task/test/` folder
   - Show the model info to demonstrate training metrics
   - Upload test images to show real-time predictions
   - Highlight the confidence scores and probability distribution

3. **Performance**:
   - Model inference is usually very fast (< 1 second)
   - GPU acceleration (CUDA) will be detected and used if available
   - Check terminal output to see device used

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Model not found | Train the model first: `python src/classification/train.py` |
| Port already in use | Change port in `app.py` line last section or kill process using port 5000 |
| CUDA out of memory | Device will fall back to CPU automatically |
| Images not loading | Make sure image format is supported (JPG, PNG, BMP) |
| Slow predictions | Running on CPU is slower; GPU is recommended |

## Notes

- Images are preprocessed using ImageNet normalization (same as training)
- Resize to 256x256 as per training configuration
- Model runs in evaluation mode (no dropout/batchnorm uncertainty)
- All computations use float32 precision

## Author

Computer Vision Project - Brain Tumor Classification
