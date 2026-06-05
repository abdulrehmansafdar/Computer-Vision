const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const segmentBtn = document.getElementById('segmentBtn');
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

    const reader = new FileReader();
    reader.onload = (e) => {
        document.getElementById('inputImage').src = e.target.result;
    };
    reader.readAsDataURL(file);

    uploadArea.innerHTML = `
        <div class="upload-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="#7c4dff" stroke-width="2">
                <polyline points="20 6 9 17 4 12"></polyline>
            </svg>
        </div>
        <p class="upload-text" style="color:#7c4dff;">${file.name}</p>
        <p class="upload-hint">Ready for segmentation</p>
    `;
    uploadArea.style.borderColor = '#7c4dff';
    segmentBtn.style.display = 'block';
}

function setupButtons() {
    segmentBtn.addEventListener('click', segmentImage);
    anotherBtn.addEventListener('click', resetUpload);
}

async function segmentImage() {
    if (!selectedFile) return;

    segmentBtn.disabled = true;
    segmentBtn.innerHTML = '<span class="btn-icon">&#8987;</span> Segmenting...';

    resultsPanel.style.display = 'block';

    const formData = new FormData();
    formData.append('image', selectedFile);

    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.error || 'Segmentation failed');
        }

        const result = await response.json();
        displayResults(result);
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        segmentBtn.disabled = false;
        segmentBtn.innerHTML = '<span class="btn-icon">&#9670;</span> Segment Tumor';
    }
}

function displayResults(result) {
    document.getElementById('resultImage').src = 'data:image/png;base64,' + result.overlay;
    document.getElementById('maskImage').src = 'data:image/png;base64,' + result.mask;
    document.getElementById('tumorArea').textContent = result.tumor_area_pct + '%';
    document.getElementById('tumorPixels').textContent = result.tumor_pixels.toLocaleString();
    document.getElementById('fileName').textContent = result.filename;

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
                    <label>Parameters</label>
                    <p>${data.params}</p>
                </div>
                <div>
                    <label>Device</label>
                    <p>${data.device}</p>
                </div>
                <div>
                    <label>Status</label>
                    <p style="color:#7c4dff;">Active</p>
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
    segmentBtn.style.display = 'none';
    resultsPanel.style.display = 'none';
    uploadArea.scrollIntoView({ behavior: 'smooth' });
}
