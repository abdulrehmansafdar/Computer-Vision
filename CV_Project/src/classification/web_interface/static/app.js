// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const uploadBtn = document.getElementById('uploadBtn');
const resultsPanel = document.getElementById('resultsPanel');
const anotherBtn = document.getElementById('anotherBtn');
const modelInfoDiv = document.getElementById('modelInfo');
const testSamplesDiv = document.getElementById('testSamples');

let selectedFile = null;

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    setupUploadArea();
    setupButtons();
    loadModelInfo();
    loadTestSamples();
});

// Setup upload area drag and drop
function setupUploadArea() {
    uploadArea.addEventListener('click', () => {
        imageInput.click();
    });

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
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    imageInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });
}

// Handle file selection
function handleFileSelect(file) {
    if (!file.type.startsWith('image/')) {
        showError('Please select an image file (JPG, PNG, BMP)');
        return;
    }

    selectedFile = file;
    uploadArea.innerHTML = `
        <svg class="upload-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="20 6 9 17 4 12"></polyline>
        </svg>
        <p class="upload-text">✓ ${file.name}</p>
        <p style="color: #7f8c8d; font-size: 0.9em; margin-top: 10px;">Ready to predict</p>
    `;
    uploadBtn.style.display = 'block';
}

// Setup buttons
function setupButtons() {
    uploadBtn.addEventListener('click', predictImage);
    anotherBtn.addEventListener('click', resetUpload);
}

// Predict image
async function predictImage() {
    if (!selectedFile) {
        showError('Please select an image first');
        return;
    }

    uploadBtn.disabled = true;
    uploadBtn.textContent = 'Predicting...';

    const formData = new FormData();
    formData.append('image', selectedFile);

    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Prediction failed');
        }

        const result = await response.json();
        displayResults(result);
    } catch (error) {
        showError(`Error: ${error.message}`);
    } finally {
        uploadBtn.disabled = false;
        uploadBtn.textContent = 'Predict';
    }
}

// Display results
function displayResults(result) {
    // Update image
    document.getElementById('resultImage').src = `data:image/jpeg;base64,${result.image}`;
    
    // Update prediction
    document.getElementById('predictionClass').textContent = result.prediction;
    document.getElementById('predictionConfidence').textContent = result.confidence;
    
    // Update file name
    document.getElementById('fileName').textContent = result.filename;
    
    // Update probability chart
    displayProbabilities(result.all_probabilities);
    
    // Show results panel
    resultsPanel.style.display = 'block';
    resultsPanel.scrollIntoView({ behavior: 'smooth' });
}

// Display probability bars
function displayProbabilities(probabilities) {
    const chart = document.getElementById('probabilitiesChart');
    chart.innerHTML = '';

    // Sort by probability
    const sorted = Object.entries(probabilities)
        .sort((a, b) => parseFloat(b[1]) - parseFloat(a[1]));

    sorted.forEach(([className, probability]) => {
        const value = parseFloat(probability);
        const bar = document.createElement('div');
        bar.className = 'probability-bar';
        
        bar.innerHTML = `
            <div class="probability-label">${className}</div>
            <div class="probability-bar-bg">
                <div class="probability-bar-fill" style="width: ${value}">
                    ${probability}
                </div>
            </div>
        `;
        
        chart.appendChild(bar);
    });
}

// Load model info
async function loadModelInfo() {
    try {
        const response = await fetch('/api/model-info');
        const data = await response.json();

        if (data.loaded) {
            modelInfoDiv.innerHTML = `
                <div>
                    <label>Model Name</label>
                    <p>${data.model_name}</p>
                </div>
                <div>
                    <label>Classes</label>
                    <p>${data.classes.length}</p>
                </div>
                <div>
                    <label>Val Accuracy</label>
                    <p>${(data.val_accuracy * 100).toFixed(2)}%</p>
                </div>
                <div>
                    <label>Device</label>
                    <p>${data.device}</p>
                </div>
            `;
        } else {
            modelInfoDiv.innerHTML = `<div class="error">Model not loaded. Please train the model first.</div>`;
        }
    } catch (error) {
        modelInfoDiv.innerHTML = `<div class="error">Error loading model info: ${error.message}</div>`;
    }
}

// Load test samples
async function loadTestSamples() {
    try {
        const response = await fetch('/api/test-samples');
        const data = await response.json();

        const samples = data.test_samples;
        
        if (Object.keys(samples).length === 0) {
            testSamplesDiv.innerHTML = '<div class="error">No test samples found</div>';
            return;
        }

        testSamplesDiv.innerHTML = '';
        Object.entries(samples).forEach(([className, count]) => {
            const card = document.createElement('div');
            card.className = 'test-sample-card';
            card.innerHTML = `
                <div class="class-name">${className}</div>
                <div class="count">${count}</div>
                <div class="label">samples</div>
            `;
            testSamplesDiv.appendChild(card);
        });
    } catch (error) {
        testSamplesDiv.innerHTML = `<div class="error">Error loading test samples: ${error.message}</div>`;
    }
}

// Reset upload
function resetUpload() {
    selectedFile = null;
    imageInput.value = '';
    uploadArea.innerHTML = `
        <svg class="upload-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
            <polyline points="17 8 12 3 7 8"></polyline>
            <line x1="12" y1="3" x2="12" y2="15"></line>
        </svg>
        <p class="upload-text">Drag and drop image here or click to select</p>
    `;
    uploadBtn.style.display = 'none';
    resultsPanel.style.display = 'none';
    uploadArea.scrollIntoView({ behavior: 'smooth' });
}

// Show error
function showError(message) {
    // Create a simple alert or notification
    alert(message);
}
