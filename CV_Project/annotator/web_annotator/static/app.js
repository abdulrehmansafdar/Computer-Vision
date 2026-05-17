const CLASS_NAMES = {
    0: 'Glioma', 1: 'Meningioma', 2: 'Pituitary', 3: 'No Tumor',
    4: 'Background', 5: 'Normal Tissue', 6: 'Lymph Node', 7: 'Vessel', 8: 'Other'
};

const CLASS_COLORS = {
    0: '#ff0000', 1: '#00ff00', 2: '#0000ff', 3: '#ffff00',
    4: '#ff00ff', 5: '#00ffff', 6: '#800000', 7: '#008000', 8: '#000080'
};

const canvas = document.getElementById('annotationCanvas');
const ctx = canvas.getContext('2d');
const emptyState = document.getElementById('emptyState');

let state = {
    image: null,
    imagePath: null,
    filename: null,
    annotations: [],
    currentTool: 'bbox',
    currentClass: 0,
    zoom: 1.0,
    panX: 0,
    panY: 0,
    isDrawing: false,
    startPoint: null,
    tempPolygon: [],
    brushPoints: [],
    imageList: [],
    currentIndex: -1,
    currentFolder: '',
    imageNaturalWidth: 0,
    imageNaturalHeight: 0,
    displayOffsetX: 0,
    displayOffsetY: 0
};

function resizeCanvas() {
    const container = canvas.parentElement;
    canvas.width = container.clientWidth;
    canvas.height = container.clientHeight;
    render();
}

window.addEventListener('resize', resizeCanvas);

function init() {
    populateClassSelect();
    populateFolderSelect();
    setupCanvasEvents();
    setupKeyboard();
    resizeCanvas();
    setTool('bbox');
}

function populateClassSelect() {
    const sel = document.getElementById('classSelect');
    sel.innerHTML = '';
    for (const [id, name] of Object.entries(CLASS_NAMES)) {
        const opt = document.createElement('option');
        opt.value = id;
        opt.textContent = `${id}: ${name}`;
        sel.appendChild(opt);
    }
}

async function populateFolderSelect() {
    try {
        const res = await fetch('/api/dataset-folders');
        const data = await res.json();
        const sel = document.getElementById('folderSelect');
        const currentVal = sel.value;
        sel.innerHTML = '<option value="">-- Select dataset folder --</option>';
        for (const folder of data.folders) {
            const opt = document.createElement('option');
            opt.value = folder;
            const display = folder.replace(/\\/g, '/').split('/').slice(-3).join('/');
            opt.textContent = display;
            sel.appendChild(opt);
        }
        if (currentVal && [...sel.options].some(o => o.value === currentVal)) {
            sel.value = currentVal;
        }
    } catch (e) {
        console.error('Failed to load folders', e);
    }
}

async function loadSelectedFolder() {
    const sel = document.getElementById('folderSelect');
    const folder = sel.value;
    if (!folder) return;
    await loadFolder(folder);
}

function uploadFiles(event) {
    const files = event.target.files;
    if (!files.length) return;

    const formData = new FormData();
    for (const file of files) {
        formData.append('files', file);
    }

    setStatus(`Uploading ${files.length} file(s)...`, '');

    fetch('/api/upload-folder', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            alert(data.error);
            return;
        }
        state.currentFolder = data.folder;
        state.imageList = data.images;
        state.currentIndex = -1;
        renderImageList();
        if (state.imageList.length > 0) {
            loadImageAt(0);
        }
        setStatus(`Uploaded ${data.count} images`, '');
    })
    .catch(err => {
        alert('Upload failed: ' + err.message);
    });

    event.target.value = '';
}

async function loadFolder(folder) {
    try {
        const res = await fetch('/api/load-folder', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({folder})
        });
        const data = await res.json();
        if (data.error) { alert(data.error); return; }
        state.currentFolder = folder;
        state.imageList = data.images;
        state.currentIndex = -1;
        renderImageList();
        if (state.imageList.length > 0) {
            loadImageAt(0);
        }
        setStatus(`Loaded ${data.count} images from folder`, '');
    } catch (e) {
        alert('Failed to load folder.');
    }
}

function renderImageList() {
    const container = document.getElementById('imageList');
    container.innerHTML = '';
    state.imageList.forEach((name, i) => {
        const div = document.createElement('div');
        div.className = 'img-item' + (i === state.currentIndex ? ' active' : '');
        div.textContent = name;
        div.onclick = () => loadImageAt(i);
        container.appendChild(div);
    });
    updateNavInfo();
}

function loadImageAt(index) {
    if (index < 0 || index >= state.imageList.length) return;
    state.currentIndex = index;
    state.filename = state.imageList[index];
    const img = new Image();
    img.onload = () => {
        state.image = img;
        state.imageNaturalWidth = img.naturalWidth;
        state.imageNaturalHeight = img.naturalHeight;
        state.annotations = [];
        state.tempPolygon = [];
        state.brushPoints = [];
        state.zoom = 1.0;
        state.panX = 0;
        state.panY = 0;
        emptyState.style.display = 'none';
        canvas.style.display = 'block';
        loadExistingAnnotations();
        render();
        renderImageList();
        setStatus(`Loaded: ${state.filename}`, `${state.imageNaturalWidth}x${state.imageNaturalHeight}`);
    };
    img.onerror = () => {
        alert('Failed to load image: ' + state.filename);
    };
    const params = new URLSearchParams({folder: state.currentFolder});
    img.src = '/api/image/' + encodeURIComponent(state.filename) + '?' + params.toString();
}

async function loadExistingAnnotations() {
    if (!state.filename || !state.currentFolder) return;
    try {
        const params = new URLSearchParams({folder: state.currentFolder});
        const res = await fetch('/api/annotations/' + encodeURIComponent(state.filename) + '?' + params.toString());
        const data = await res.json();
        if (data && data.annotations) {
            state.annotations = data.annotations;
            render();
            updateAnnotationList();
            setStatus(`Loaded ${state.annotations.length} existing annotations`, '');
        }
    } catch (e) {
        // No existing annotations - fine
    }
}

function prevImage() {
    if (state.currentIndex > 0) loadImageAt(state.currentIndex - 1);
}

function nextImage() {
    if (state.currentIndex < state.imageList.length - 1) loadImageAt(state.currentIndex + 1);
}

function updateNavInfo() {
    const el = document.getElementById('navInfo');
    if (state.imageList.length === 0) {
        el.textContent = 'No images';
    } else {
        el.textContent = `${state.currentIndex + 1} / ${state.imageList.length}`;
    }
}

function setTool(tool) {
    state.currentTool = tool;
    state.isDrawing = false;
    state.startPoint = null;
    if (tool !== 'polygon') {
        state.tempPolygon = [];
    }
    document.querySelectorAll('.tool-btn-group button').forEach(b => b.classList.remove('tool-active'));
    const map = {bbox: 'toolBbox', polygon: 'toolPolygon', brush: 'toolBrush', pan: 'toolPan'};
    document.getElementById(map[tool]).classList.add('tool-active');
    canvas.style.cursor = tool === 'pan' ? 'grab' : 'crosshair';
    setStatus(`Tool: ${tool.charAt(0).toUpperCase() + tool.slice(1)}`, '');
}

function onClassChanged() {
    state.currentClass = parseInt(document.getElementById('classSelect').value);
}

function zoomIn() {
    state.zoom *= 1.2;
    state.zoom = Math.min(10, state.zoom);
    updateZoomDisplay();
    render();
}

function zoomOut() {
    state.zoom /= 1.2;
    state.zoom = Math.max(0.1, state.zoom);
    updateZoomDisplay();
    render();
}

function resetZoom() {
    state.zoom = 1.0;
    state.panX = 0;
    state.panY = 0;
    updateZoomDisplay();
    render();
}

function updateZoomDisplay() {
    document.getElementById('zoomLevel').textContent = Math.round(state.zoom * 100) + '%';
}

function undo() {
    if (state.annotations.length > 0) {
        state.annotations.pop();
        render();
        updateAnnotationList();
        setStatus('Undo: removed last annotation', '');
    }
}

function clearAll() {
    if (state.annotations.length === 0) return;
    if (!confirm('Clear all annotations?')) return;
    state.annotations = [];
    state.tempPolygon = [];
    render();
    updateAnnotationList();
    setStatus('All annotations cleared', '');
}

function imageToDisplay(imgX, imgY) {
    const cw = canvas.width, ch = canvas.height;
    const imgW = state.imageNaturalWidth * state.zoom;
    const imgH = state.imageNaturalHeight * state.zoom;
    const ox = (cw - imgW) / 2 + state.panX;
    const oy = (ch - imgH) / 2 + state.panY;
    return {x: imgX * state.zoom + ox, y: imgY * state.zoom + oy};
}

function displayToImage(dx, dy) {
    const cw = canvas.width, ch = canvas.height;
    const imgW = state.imageNaturalWidth * state.zoom;
    const imgH = state.imageNaturalHeight * state.zoom;
    const ox = (cw - imgW) / 2 + state.panX;
    const oy = (ch - imgH) / 2 + state.panY;
    return {x: (dx - ox) / state.zoom, y: (dy - oy) / state.zoom};
}

function render() {
    if (!state.image) return;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = '#11111b';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    const cw = canvas.width, ch = canvas.height;
    const imgW = state.imageNaturalWidth * state.zoom;
    const imgH = state.imageNaturalHeight * state.zoom;
    const ox = (cw - imgW) / 2 + state.panX;
    const oy = (ch - imgH) / 2 + state.panY;
    state.displayOffsetX = ox;
    state.displayOffsetY = oy;

    ctx.drawImage(state.image, ox, oy, imgW, imgH);

    for (const ann of state.annotations) {
        drawAnnotation(ann, ox, oy);
    }

    if (state.currentTool === 'polygon' && state.tempPolygon.length > 0) {
        ctx.globalAlpha = 1;
        ctx.strokeStyle = CLASS_COLORS[state.currentClass];
        ctx.lineWidth = 2;
        ctx.beginPath();
        const first = imageToDisplay(state.tempPolygon[0].x, state.tempPolygon[0].y);
        ctx.moveTo(first.x, first.y);
        for (let i = 1; i < state.tempPolygon.length; i++) {
            const p = imageToDisplay(state.tempPolygon[i].x, state.tempPolygon[i].y);
            ctx.lineTo(p.x, p.y);
        }
        ctx.stroke();
        for (const pt of state.tempPolygon) {
            const dp = imageToDisplay(pt.x, pt.y);
            ctx.fillStyle = CLASS_COLORS[state.currentClass];
            ctx.beginPath();
            ctx.arc(dp.x, dp.y, 4, 0, Math.PI * 2);
            ctx.fill();
        }
    }
}

function drawAnnotation(ann, ox, oy) {
    const color = CLASS_COLORS[ann.class] || '#ff0000';
    ctx.globalAlpha = 0.5;

    if (ann.type === 'bbox') {
        const p1 = imageToDisplay(ann.x1, ann.y1);
        const p2 = imageToDisplay(ann.x2, ann.y2);
        ctx.fillStyle = color;
        ctx.fillRect(p1.x, p1.y, p2.x - p1.x, p2.y - p1.y);
        ctx.globalAlpha = 1;
        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        ctx.strokeRect(p1.x, p1.y, p2.x - p1.x, p2.y - p1.y);
        const label = CLASS_NAMES[ann.class] || 'Unknown';
        ctx.fillStyle = color;
        ctx.font = '12px sans-serif';
        ctx.fillText(label, p1.x + 2, p1.y - 4);
    } else if (ann.type === 'polygon') {
        ctx.globalAlpha = 1;
        ctx.fillStyle = color;
        ctx.beginPath();
        const first = imageToDisplay(ann.points[0].x, ann.points[0].y);
        ctx.moveTo(first.x, first.y);
        for (let i = 1; i < ann.points.length; i++) {
            const p = imageToDisplay(ann.points[i].x, ann.points[i].y);
            ctx.lineTo(p.x, p.y);
        }
        ctx.closePath();
        ctx.globalAlpha = 0.3;
        ctx.fill();
        ctx.globalAlpha = 1;
        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        ctx.stroke();
    } else if (ann.type === 'brush') {
        if (ann.points.length < 2) return;
        ctx.globalAlpha = 0.6;
        ctx.fillStyle = color;
        ctx.strokeStyle = color;
        ctx.lineWidth = 3;
        ctx.beginPath();
        const first = imageToDisplay(ann.points[0].x, ann.points[0].y);
        ctx.moveTo(first.x, first.y);
        for (let i = 1; i < ann.points.length; i++) {
            const p = imageToDisplay(ann.points[i].x, ann.points[i].y);
            ctx.lineTo(p.x, p.y);
        }
        ctx.stroke();
    }
}

// --- Mouse Events ---

let panStartX = 0, panStartY = 0;
let panOrigX = 0, panOrigY = 0;

function setupCanvasEvents() {
    canvas.addEventListener('mousedown', onMouseDown);
    canvas.addEventListener('mousemove', onMouseMove);
    canvas.addEventListener('mouseup', onMouseUp);
    canvas.addEventListener('dblclick', onDoubleClick);
    canvas.addEventListener('wheel', onWheel);
    canvas.addEventListener('contextmenu', e => e.preventDefault());
}

function getMousePos(e) {
    const rect = canvas.getBoundingClientRect();
    return {x: e.clientX - rect.left, y: e.clientY - rect.top};
}

function onMouseDown(e) {
    if (!state.image) return;
    const pos = getMousePos(e);
    const imgPos = displayToImage(pos.x, pos.y);

    if (e.button === 0) {
        if (state.currentTool === 'bbox') {
            state.isDrawing = true;
            state.startPoint = imgPos;
        } else if (state.currentTool === 'polygon') {
            state.tempPolygon.push({x: imgPos.x, y: imgPos.y});
            render();
        } else if (state.currentTool === 'brush') {
            state.isDrawing = true;
            state.brushPoints = [{x: imgPos.x, y: imgPos.y}];
        } else if (state.currentTool === 'pan') {
            state.isDrawing = true;
            canvas.style.cursor = 'grabbing';
            panStartX = pos.x;
            panStartY = pos.y;
            panOrigX = state.panX;
            panOrigY = state.panY;
        }
    }
}

function onMouseMove(e) {
    if (!state.image) return;
    const pos = getMousePos(e);
    const imgPos = displayToImage(pos.x, pos.y);

    if (state.currentTool === 'pan' && state.isDrawing) {
        state.panX = panOrigX + (pos.x - panStartX);
        state.panY = panOrigY + (pos.y - panStartY);
        render();
        return;
    }

    if (state.currentTool === 'bbox' && state.isDrawing && state.startPoint) {
        render();
        const ox = state.displayOffsetX, oy = state.displayOffsetY;
        const p1 = imageToDisplay(state.startPoint.x, state.startPoint.y);
        const p2 = pos;
        ctx.globalAlpha = 0.7;
        ctx.fillStyle = CLASS_COLORS[state.currentClass];
        ctx.fillRect(p1.x, p1.y, p2.x - p1.x, p2.y - p1.y);
        ctx.globalAlpha = 1;
        ctx.strokeStyle = CLASS_COLORS[state.currentClass];
        ctx.lineWidth = 2;
        ctx.strokeRect(p1.x, p1.y, p2.x - p1.x, p2.y - p1.y);
        return;
    }

    if (state.currentTool === 'brush' && state.isDrawing) {
        state.brushPoints.push({x: imgPos.x, y: imgPos.y});
        render();
        const ox = state.displayOffsetX, oy = state.displayOffsetY;
        const pts = state.brushPoints;
        ctx.globalAlpha = 0.6;
        ctx.strokeStyle = CLASS_COLORS[state.currentClass];
        ctx.lineWidth = 3;
        ctx.beginPath();
        const first = imageToDisplay(pts[0].x, pts[0].y);
        ctx.moveTo(first.x, first.y);
        for (let i = 1; i < pts.length; i++) {
            const p = imageToDisplay(pts[i].x, pts[i].y);
            ctx.lineTo(p.x, p.y);
        }
        ctx.stroke();
    }

    if (state.currentTool === 'polygon' && state.tempPolygon.length > 0) {
        render();
        const pts = state.tempPolygon;
        ctx.globalAlpha = 1;
        ctx.strokeStyle = CLASS_COLORS[state.currentClass];
        ctx.lineWidth = 2;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        const first = imageToDisplay(pts[0].x, pts[0].y);
        ctx.moveTo(first.x, first.y);
        for (let i = 1; i < pts.length; i++) {
            const p = imageToDisplay(pts[i].x, pts[i].y);
            ctx.lineTo(p.x, p.y);
        }
        ctx.lineTo(pos.x, pos.y);
        ctx.stroke();
        ctx.setLineDash([]);
    }
}

function onMouseUp(e) {
    if (!state.image) return;

    if (state.currentTool === 'pan' && state.isDrawing) {
        state.isDrawing = false;
        canvas.style.cursor = 'grab';
        return;
    }

    if (state.currentTool === 'bbox' && state.isDrawing && state.startPoint) {
        const pos = getMousePos(e);
        const imgPos = displayToImage(pos.x, pos.y);
        const x1 = Math.min(state.startPoint.x, imgPos.x);
        const y1 = Math.min(state.startPoint.y, imgPos.y);
        const x2 = Math.max(state.startPoint.x, imgPos.x);
        const y2 = Math.max(state.startPoint.y, imgPos.y);
        const w = x2 - x1, h = y2 - y1;
        if (w > 5 && h > 5) {
            state.annotations.push({
                type: 'bbox',
                class: state.currentClass,
                x1: Math.round(x1), y1: Math.round(y1),
                x2: Math.round(x2), y2: Math.round(y2)
            });
            setStatus(`Added bbox: ${CLASS_NAMES[state.currentClass]}`, '');
        }
        state.isDrawing = false;
        state.startPoint = null;
        render();
        updateAnnotationList();
        return;
    }

    if (state.currentTool === 'brush' && state.isDrawing) {
        if (state.brushPoints.length >= 2) {
            state.annotations.push({
                type: 'brush',
                class: state.currentClass,
                points: state.brushPoints.map(p => ({x: Math.round(p.x), y: Math.round(p.y)}))
            });
            setStatus(`Added brush stroke: ${CLASS_NAMES[state.currentClass]}`, '');
        }
        state.isDrawing = false;
        state.brushPoints = [];
        render();
        updateAnnotationList();
    }
}

function onDoubleClick(e) {
    if (!state.image || state.currentTool !== 'polygon') return;
    if (state.tempPolygon.length >= 3) {
        state.annotations.push({
            type: 'polygon',
            class: state.currentClass,
            points: state.tempPolygon.map(p => ({x: Math.round(p.x), y: Math.round(p.y)}))
        });
        state.tempPolygon = [];
        render();
        updateAnnotationList();
        setStatus(`Added polygon: ${CLASS_NAMES[state.currentClass]}`, '');
    } else if (state.tempPolygon.length > 0) {
        state.tempPolygon = [];
        render();
    }
}

function onWheel(e) {
    if (!state.image) return;
    if (e.ctrlKey) {
        e.preventDefault();
        const delta = e.deltaY > 0 ? -1 : 1;
        if (delta > 0) {
            state.zoom *= 1.1;
        } else {
            state.zoom /= 1.1;
        }
        state.zoom = Math.max(0.1, Math.min(10, state.zoom));
        updateZoomDisplay();
        render();
    }
}

// --- Keyboard Shortcuts ---

function setupKeyboard() {
    document.addEventListener('keydown', e => {
        if (e.ctrlKey && e.key === 'o') { e.preventDefault(); document.getElementById('fileUpload').click(); }
        if (e.ctrlKey && e.key === 's') { e.preventDefault(); saveAnnotations(); }
        if (e.ctrlKey && e.key === 'z') { e.preventDefault(); undo(); }
        if (e.ctrlKey && e.key === 'l') { e.preventDefault(); loadAnnotations(); }
        if (e.key === 'Equal' && e.ctrlKey) { e.preventDefault(); zoomIn(); }
        if (e.key === 'Minus' && e.ctrlKey) { e.preventDefault(); zoomOut(); }
        if (e.key === '0' && e.ctrlKey) { e.preventDefault(); resetZoom(); }
        if (e.key === '1') setTool('bbox');
        if (e.key === '2') setTool('polygon');
        if (e.key === '3') setTool('brush');
        if (e.key === '4') setTool('pan');
    });
}

function updateAnnotationList() {
    const container = document.getElementById('annotationList');
    const countEl = document.getElementById('annCount');
    container.innerHTML = '';
    countEl.textContent = state.annotations.length;
    state.annotations.forEach((ann, i) => {
        const div = document.createElement('div');
        div.className = 'annotation-item';
        const className = CLASS_NAMES[ann.class] || 'Unknown';
        div.innerHTML = `<span><span class="class-badge" style="background:${CLASS_COLORS[ann.class]}"></span>${ann.type} - ${className}</span>`;
        const delBtn = document.createElement('span');
        delBtn.textContent = 'x';
        delBtn.style.cursor = 'pointer';
        delBtn.style.color = '#f38ba8';
        delBtn.onclick = () => {
            state.annotations.splice(i, 1);
            render();
            updateAnnotationList();
        };
        div.appendChild(delBtn);
        container.appendChild(div);
    });
}

// --- Save / Export ---

function getImagePath() {
    return state.currentFolder + '/' + state.filename;
}

async function saveAnnotations() {
    if (!state.image || !state.filename) {
        alert('No image loaded.');
        return;
    }
    const format = document.getElementById('formatSelect').value;
    const data = {
        image_path: getImagePath(),
        filename: state.filename,
        folder: state.currentFolder,
        annotations: state.annotations,
        class_id: state.currentClass,
        class_name: CLASS_NAMES[state.currentClass],
        format: format
    };
    try {
        const res = await fetch('/api/save-annotations', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });
        const result = await res.json();
        if (result.success) {
            setStatus(`Annotations saved (${format} format)`, '');
        }
    } catch (e) {
        alert('Failed to save annotations.');
    }
}

async function saveMask() {
    if (!state.image || !state.filename || state.annotations.length === 0) {
        alert('No annotations to save as mask.');
        return;
    }
    const data = {
        filename: state.filename,
        folder: state.currentFolder,
        annotations: state.annotations
    };
    try {
        const res = await fetch('/api/save-mask', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });
        const result = await res.json();
        if (result.success) {
            setStatus('Mask saved', '');
        }
    } catch (e) {
        alert('Failed to save mask.');
    }
}

async function exportAll() {
    if (state.annotations.length === 0) {
        alert('No annotations to export.');
        return;
    }
    const format = document.getElementById('formatSelect').value;
    let annData;
    if (state.currentClass === 3) {
        annData = [{
            image: getImagePath(),
            filename: state.filename,
            class: 'no_tumor',
            class_id: 3,
            annotations: [],
            bbox: null,
            note: 'No tumor present - healthy brain scan'
        }];
    } else {
        annData = [{
            image: getImagePath(),
            filename: state.filename,
            class: CLASS_NAMES[state.currentClass],
            class_id: state.currentClass,
            annotations: state.annotations,
            bbox: state.annotations.length > 0 && state.annotations[state.annotations.length - 1].type === 'bbox'
                ? [state.annotations[state.annotations.length - 1].x1, state.annotations[state.annotations.length - 1].y1,
                   state.annotations[state.annotations.length - 1].x2, state.annotations[state.annotations.length - 1].y2]
                : null
        }];
    }
    try {
        const res = await fetch('/api/export-all', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({format, annotations_list: annData})
        });
        const result = await res.json();
        if (result.success) {
            setStatus(`Exported ${format} format`, '');
            alert(`Annotations exported to ${result.path}`);
        }
    } catch (e) {
        alert('Failed to export annotations.');
    }
}

async function loadAnnotations() {
    const filepath = prompt('Enter path to annotations JSON file:');
    if (!filepath) return;
    try {
        const res = await fetch('/api/annotations/' + encodeURIComponent(filepath));
        const data = await res.json();
        if (data && data.annotations) {
            state.annotations = data.annotations;
            render();
            updateAnnotationList();
            setStatus(`Loaded ${state.annotations.length} annotations`, '');
        }
    } catch (e) {
        alert('Failed to load annotations.');
    }
}

// --- UI Helpers ---

function setStatus(msg, info) {
    document.getElementById('statusMessage').textContent = msg;
    if (info) document.getElementById('statusInfo').textContent = info;
}

function showAbout() {
    alert(
        'Medical Image Annotation Tool\n\n' +
        'For BRISC Brain Tumor Dataset annotation\n' +
        'Supports: Bounding Box, Polygon, Brush tools\n' +
        'Export formats: COCO, YOLO, Custom JSON\n\n' +
        'Web version based on PyQt5 original'
    );
}

function showShortcuts() {
    alert(
        'Keyboard Shortcuts:\n' +
        'Ctrl+O: Upload Images\n' +
        'Ctrl+S: Save Annotations\n' +
        'Ctrl+Z: Undo\n' +
        'Ctrl+L: Load Annotations\n' +
        'Ctrl++: Zoom In\n' +
        'Ctrl+-: Zoom Out\n' +
        'Ctrl+0: Reset Zoom\n' +
        '1: BBox Tool\n' +
        '2: Polygon Tool\n' +
        '3: Brush Tool\n' +
        '4: Pan Tool'
    );
}

document.addEventListener('DOMContentLoaded', init);
