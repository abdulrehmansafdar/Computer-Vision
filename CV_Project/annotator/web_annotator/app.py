import os
import json
import sys
from flask import Flask, request, jsonify, send_file, render_template
from PIL import Image, ImageDraw
import io
import base64

app = Flask(__name__,
    static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static'),
    template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max upload

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, 'data')
ANNOTATIONS_DIR = os.path.join(PROJECT_DIR, 'annotations')

current_folder_path = None
current_folder_images = []


def find_image_dirs(base_path):
    image_dirs = []
    if not os.path.exists(base_path):
        return image_dirs
    for root, dirs, files in os.walk(base_path):
        for f in files:
            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                if root not in image_dirs:
                    image_dirs.append(root)
                break
    return sorted(image_dirs)


def get_image_files(folder_path):
    images = []
    if not folder_path or not os.path.exists(folder_path):
        return images
    for f in sorted(os.listdir(folder_path)):
        if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
            images.append(f)
    return images


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/dataset-folders')
def dataset_folders():
    folders = find_image_dirs(DATA_DIR)
    return jsonify({'folders': folders})


@app.route('/api/load-folder', methods=['POST'])
def load_folder():
    global current_folder_path, current_folder_images
    data = request.get_json()
    folder = data.get('folder', '')
    if not os.path.exists(folder):
        return jsonify({'error': 'Folder not found'}), 404
    current_folder_path = folder
    current_folder_images = get_image_files(folder)
    return jsonify({
        'folder': folder,
        'images': current_folder_images,
        'count': len(current_folder_images)
    })


@app.route('/api/images')
def list_images():
    if not current_folder_path:
        return jsonify({'images': []})
    images = get_image_files(current_folder_path)
    return jsonify({'images': images, 'folder': current_folder_path})


@app.route('/api/image/<path:filename>')
def serve_image(filename):
    folder = request.args.get('folder', current_folder_path or DATA_DIR)
    filepath = os.path.join(folder, filename)
    if not os.path.exists(filepath):
        alt_paths = []
        for root, _, files in os.walk(DATA_DIR):
            if filename in files:
                alt_paths.append(os.path.join(root, filename))
        if alt_paths:
            filepath = alt_paths[0]
        else:
            return jsonify({'error': 'Image not found'}), 404
    return send_file(filepath, mimetype='image/jpeg')


@app.route('/api/annotations/<path:filename>')
def get_annotations(filename):
    folder = request.args.get('folder', current_folder_path or '')
    base_name = os.path.splitext(filename)[0]
    ann_file_candidates = [
        os.path.join(folder, f"{base_name}_annotations.json"),
        os.path.join(ANNOTATIONS_DIR, 'coco', f"{base_name}_annotations.json"),
        os.path.join(ANNOTATIONS_DIR, 'custom', f"{base_name}_annotations.json"),
    ]
    for ann_path in ann_file_candidates:
        if os.path.exists(ann_path):
            with open(ann_path, 'r') as f:
                return jsonify(json.load(f))
    return jsonify(None)


@app.route('/api/save-annotations', methods=['POST'])
def save_annotations():
    data = request.get_json()
    image_path = data.get('image_path', '')
    annotations = data.get('annotations', [])
    class_id = data.get('class_id', 0)
    class_name = data.get('class_name', 'Unknown')
    export_format = data.get('format', 'custom')
    filename = data.get('filename', 'image.jpg')

    base_name = os.path.splitext(filename)[0]

    save_dir = os.path.join(ANNOTATIONS_DIR, export_format)
    os.makedirs(save_dir, exist_ok=True)

    bbox = None
    if annotations and annotations[-1].get('type') == 'bbox':
        ann = annotations[-1]
        bbox = [ann['x1'], ann['y1'], ann['x2'], ann['y2']]

    ann_data = {
        'image_path': image_path,
        'filename': filename,
        'class': class_name,
        'class_id': class_id,
        'annotations': annotations,
        'bbox': bbox
    }

    ann_file = os.path.join(save_dir, f"{base_name}_annotations.json")
    with open(ann_file, 'w') as f:
        json.dump(ann_data, f, indent=2)

    # Save annotated image
    if annotations:
        img_path = image_path
        if not os.path.exists(img_path):
            folder = data.get('folder', current_folder_path or DATA_DIR)
            img_path = os.path.join(folder, filename)
        if os.path.exists(img_path):
            try:
                img = Image.open(img_path).convert('RGB')
                draw = ImageDraw.Draw(img)
                colors = [
                    (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0),
                    (255, 0, 255), (0, 255, 255), (128, 0, 0), (0, 128, 0), (0, 0, 128)
                ]
                for ann in annotations:
                    if ann['type'] == 'bbox':
                        color = colors[ann.get('class', 0) % len(colors)]
                        draw.rectangle([ann['x1'], ann['y1'], ann['x2'], ann['y2']], outline=color, width=3)
                annotated_file = os.path.join(save_dir, f"{base_name}_annotated.jpg")
                img.save(annotated_file, 'JPEG', quality=95)
            except Exception as e:
                pass

    return jsonify({'success': True, 'path': ann_file})


@app.route('/api/export-all', methods=['POST'])
def export_all():
    data = request.get_json()
    export_format = data.get('format', 'custom')
    all_annotations_list = data.get('annotations_list', [])

    save_dir = os.path.join(ANNOTATIONS_DIR, export_format)
    os.makedirs(save_dir, exist_ok=True)

    output_path = os.path.join(save_dir, "annotations_export.json")
    with open(output_path, 'w') as f:
        json.dump(all_annotations_list, f, indent=2)

    return jsonify({'success': True, 'path': output_path})


@app.route('/api/save-mask', methods=['POST'])
def save_mask():
    data = request.get_json()
    annotations = data.get('annotations', [])
    filename = data.get('filename', 'image.jpg')
    folder = data.get('folder', current_folder_path or DATA_DIR)

    img_path = os.path.join(folder, filename)
    if not os.path.exists(img_path):
        return jsonify({'error': 'Image not found'}), 404

    img = Image.open(img_path)
    mask = Image.new('L', img.size, 0)
    draw = ImageDraw.Draw(mask)

    for ann in annotations:
        if ann['type'] == 'bbox':
            color = (ann.get('class', 0) * 25) % 256
            draw.rectangle([ann['x1'], ann['y1'], ann['x2'], ann['y2']], fill=color)

    base_name = os.path.splitext(filename)[0]
    mask_dir = os.path.join(ANNOTATIONS_DIR, 'masks')
    os.makedirs(mask_dir, exist_ok=True)
    mask_file = os.path.join(mask_dir, f"{base_name}_mask.png")
    mask.save(mask_file)

    return jsonify({'success': True, 'path': mask_file})


UPLOAD_DIR = os.path.join(DATA_DIR, 'uploads')

@app.route('/api/upload-folder', methods=['POST'])
def upload_folder():
    global current_folder_path, current_folder_images
    uploaded = request.files.getlist('files')
    if not uploaded:
        return jsonify({'error': 'No files uploaded'}), 400

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    saved_files = []
    for f in uploaded:
        if f.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
            filename = os.path.basename(f.filename)
            save_path = os.path.join(UPLOAD_DIR, filename)
            counter = 1
            while os.path.exists(save_path):
                name, ext = os.path.splitext(filename)
                save_path = os.path.join(UPLOAD_DIR, f"{name}_{counter}{ext}")
                counter += 1
            f.save(save_path)
            saved_files.append(os.path.basename(save_path))

    saved_files.sort()
    current_folder_path = UPLOAD_DIR
    current_folder_images = saved_files

    return jsonify({
        'folder': UPLOAD_DIR,
        'images': saved_files,
        'count': len(saved_files)
    })


if __name__ == '__main__':
    print("=" * 60)
    print("Web Annotation Tool - BRISC Brain Tumor Dataset")
    print("=" * 60)
    print(f"Data directory: {DATA_DIR}")
    print(f"Annotations directory: {ANNOTATIONS_DIR}")
    print()
    print("Starting server at http://localhost:5000")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=True)
