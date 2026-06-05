const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const resultsPanel = document.getElementById('resultsPanel');
const anotherBtn = document.getElementById('anotherBtn');
const modelInfoDiv = document.getElementById('modelInfo');

let selectedFile = null;

document.addEventListener('DOMContentLoaded', function() {
    setupUploadArea();
    setupButtons();
    loadModelInfo();
});

function setupUploadArea() {
    uploadArea.addEventListener('click', () => imageInput.click());

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            handleFileSelect(e.dataTransfer.files[0]);
        }
    });

    imageInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });
}

function handleFileSelect(file) {
    if (!file.type.startsWith('image/')) {
        alert('Please select an image file.');
        return;
    }
    selectedFile = file;
    uploadArea.innerHTML = `
        <div class="upload-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="#00ff88" stroke-width="2">
                <polyline points="20 6 9 17 4 12"></polyline>
            </svg>
        </div>
        <p class="upload-text" style="color:#00ff88;">${file.name}</p>
        <p class="upload-hint">Ready for analysis</p>
    `;
    uploadArea.style.borderColor = '#00ff88';
    analyzeBtn.style.display = 'block';
}

function setupButtons() {
    analyzeBtn.addEventListener('click', analyzeImage);
    anotherBtn.addEventListener('click', resetUpload);
}

async function analyzeImage() {
    if (!selectedFile) return;

    analyzeBtn.disabled = true;
    analyzeBtn.innerHTML = '<span class="btn-icon">&#8987;</span> Analyzing...';

    const formData = new FormData();
    formData.append('image', selectedFile);

    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || 'Analysis failed');
        }

        const result = await response.json();
        displayResults(result);
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        analyzeBtn.disabled = false;
        analyzeBtn.innerHTML = '<span class="btn-icon">&#9733;</span> Detect Tumors';
    }
}

function displayResults(result) {
    document.getElementById('resultImage').src = 'data:image/png;base64,' + result.image;
    document.getElementById('detCount').textContent = result.num_detections;
    document.getElementById('detClasses').textContent = result.classes_found.length;
    document.getElementById('fileName').textContent = result.filename;

    const container = document.getElementById('detectionsContainer');
    container.innerHTML = '';

    const COLORS = { 'glioma': '#ff4444', 'meningioma': '#44cc44', 'pituitary': '#4488ff' };

    result.detections.forEach((det, i) => {
        const item = document.createElement('div');
        item.className = 'detection-item';
        const color = COLORS[det.class_name] || '#ffaa00';
        item.style.borderLeftColor = color;
        item.innerHTML = `
            <div class="detection-color" style="background:${color};"></div>
            <div class="detection-details">
                <div class="detection-class">${det.class_name}</div>
                <div class="detection-meta">
                    Confidence: ${(det.confidence * 100).toFixed(1)}% &bull;
                    Box: (${det.bbox[0]}, ${det.bbox[1]}) - (${det.bbox[2]}, ${det.bbox[3]})
                </div>
            </div>
        `;
        container.appendChild(item);
    });

    resultsPanel.style.display = 'block';
    resultsPanel.scrollIntoView({ behavior: 'smooth' });
}

async function loadModelInfo() {
    try {
        const response = await fetch('/api/model-info');
        const data = await response.json();

        if (data.loaded) {
            modelInfoDiv.innerHTML = `
                <div>
                    <label>Model</label>
                    <p>${data.model_type}</p>
                </div>
                <div>
                    <label>Classes</label>
                    <p>${data.num_classes}</p>
                </div>
                <div>
                    <label>Threshold</label>
                    <p>${data.conf_threshold}</p>
                </div>
                <div>
                    <label>Status</label>
                    <p style="color:#00ff88;">Active</p>
                </div>
            `;
        } else {
            modelInfoDiv.innerHTML = `<div class="error">Model not loaded</div>`;
        }
    } catch (error) {
        modelInfoDiv.innerHTML = `<div class="error">Error: ${error.message}</div>`;
    }
}

function resetUpload() {
    selectedFile = null;
    imageInput.value = '';
    uploadArea.innerHTML = `
        <div class="upload-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 12a9 9 0 1 1-9-9"></path>
                <path d="M12 8v8"></path>
                <path d="M8 12h8"></path>
            </svg>
        </div>
        <p class="upload-text">Drop MRI image here or click to select</p>
        <p class="upload-hint">JPG, PNG &bull; Brain MRI scans</p>
    `;
    uploadArea.style.borderColor = '';
    analyzeBtn.style.display = 'none';
    resultsPanel.style.display = 'none';
    uploadArea.scrollIntoView({ behavior: 'smooth' });
}
