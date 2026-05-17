import sys
import os
import json
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                             QListWidget, QToolBar, QAction, QStatusBar, 
                             QMessageBox, QComboBox, QSpinBox, QGroupBox,
                             QMenuBar, QMenu, QToolButton)
from PyQt5.QtCore import Qt, QPoint, QRect, pyqtSignal, QObject
from PyQt5.QtGui import QPixmap, QImage, QPainter, QPen, QColor, QBrush, QIcon, QCursor

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("Warning: Pillow not installed. Some features may not work.")


class AnnotationSignal(QObject):
    annotation_changed = pyqtSignal()
    status_update = pyqtSignal(str)


class Canvas(QWidget):
    status_update = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.image = None
        self.annotations = []
        self.current_tool = "bbox"
        self.current_class = 0
        self.class_colors = {
            0: QColor(255, 0, 0),
            1: QColor(0, 255, 0),
            2: QColor(0, 0, 255),
            3: QColor(255, 255, 0),
            4: QColor(255, 0, 255),
            5: QColor(0, 255, 255),
            6: QColor(128, 0, 0),
            7: QColor(0, 128, 0),
            8: QColor(0, 0, 128),
        }
        self.class_names = {
            0: "Glioma",
            1: "Meningioma",
            2: "Pituitary",
            3: "No Tumor",
            4: "Background",
            5: "Normal Tissue",
            6: "Lymph Node",
            7: "Vessel",
            8: "Other"
        }
        self.start_point = None
        self.temp_polygon = []
        self.is_drawing = False
        self.current_annotation = None
        self.zoom_level = 1.0
        self.pan_offset = QPoint(0, 0)
        self.setMinimumSize(800, 600)
        self.setMouseTracking(True)

    def set_image(self, image_path):
        if PIL_AVAILABLE:
            pil_img = Image.open(image_path)
            pil_img = pil_img.convert("RGB")
            img_array = np.array(pil_img)
            height, width, channel = img_array.shape
            bytes_per_line = 3 * width
            q_image = QImage(img_array.data, width, height, bytes_per_line, QImage.Format_RGB888)
            self.image = QPixmap.fromImage(q_image)
        else:
            self.image = QPixmap(image_path)
        self.annotations = []
        self.zoom_level = 1.0
        self.pan_offset = QPoint(0, 0)
        self.update()

    def set_tool(self, tool):
        self.current_tool = tool
        if tool == "bbox":
            self.setCursor(QCursor(Qt.CrossCursor))
        elif tool == "polygon":
            self.setCursor(QCursor(Qt.CrossCursor))
        elif tool == "brush":
            self.setCursor(QCursor(Qt.SizeAllCursor))
        elif tool == "pan":
            self.setCursor(QCursor(Qt.OpenHandCursor))

    def set_class(self, class_id):
        self.current_class = class_id

    def mousePressEvent(self, event):
        if self.image is None:
            return
        
        pos = self.map_to_image(event.pos())
        
        if self.current_tool == "bbox":
            self.start_point = pos
            self.is_drawing = True
        elif self.current_tool == "polygon":
            self.temp_polygon.append(pos)
            self.update()
        elif self.current_tool == "brush":
            self.is_drawing = True
            self.draw_brush_stroke(pos)
        elif self.current_tool == "pan":
            self.setCursor(QCursor(Qt.ClosedHandCursor))

    def mouseMoveEvent(self, event):
        if self.image is None:
            return
        
        pos = self.map_to_image(event.pos())
        
        if self.current_tool == "bbox" and self.is_drawing and self.start_point:
            self.current_annotation = {
                'type': 'bbox',
                'class': self.current_class,
                'x1': min(self.start_point.x(), pos.x()),
                'y1': min(self.start_point.y(), pos.y()),
                'x2': max(self.start_point.x(), pos.x()),
                'y2': max(self.start_point.y(), pos.y())
            }
            self.update()
        elif self.current_tool == "brush" and self.is_drawing:
            self.draw_brush_stroke(pos)
        elif self.current_tool == "pan" and self.is_drawing:
            delta = event.pos() - self.last_pan_pos
            self.pan_offset += delta
            self.update()
            self.last_pan_pos = event.pos()

    def mouseReleaseEvent(self, event):
        if self.image is None:
            return
        
        if self.current_tool == "bbox" and self.is_drawing:
            self.annotations.append(self.current_annotation.copy())
            self.current_annotation = None
            self.is_drawing = False
            self.status_update.emit(f"Added bbox: {self.class_names.get(self.current_class, 'Unknown')}")
        elif self.current_tool == "pan":
            self.setCursor(QCursor(Qt.OpenHandCursor))

    def draw_brush_stroke(self, pos):
        brush_annotation = {
            'type': 'brush',
            'class': self.current_class,
            'points': [pos]
        }
        self.annotations.append(brush_annotation)

    def map_to_image(self, widget_pos):
        if self.image is None:
            return QPoint(0, 0)
        
        scaled_width = int(self.image.width() * self.zoom_level)
        scaled_height = int(self.image.height() * self.zoom_level)
        x_offset = (self.width() - scaled_width) // 2 + self.pan_offset.x()
        y_offset = (self.height() - scaled_height) // 2 + self.pan_offset.y()
        
        img_x = (widget_pos.x() - x_offset) / self.zoom_level
        img_y = (widget_pos.y() - y_offset) / self.zoom_level
        
        return QPoint(int(img_x), int(img_y))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(50, 50, 50))
        
        if self.image is None:
            painter.setPen(QColor(200, 200, 200))
            painter.drawText(self.rect(), Qt.AlignCenter, "No image loaded. Click 'Load Image' or 'Load Folder' to begin.")
            return
        
        scaled_pixmap = self.image.scaled(
            int(self.image.width() * self.zoom_level),
            int(self.image.height() * self.zoom_level),
            Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        
        x = (self.width() - scaled_pixmap.width()) // 2 + self.pan_offset.x()
        y = (self.height() - scaled_pixmap.height()) // 2 + self.pan_offset.y()
        
        painter.drawPixmap(x, y, scaled_pixmap)
        
        painter.setOpacity(0.5)
        for ann in self.annotations:
            self.draw_annotation(painter, ann, scaled_pixmap, x, y)
        
        if self.current_annotation:
            painter.setOpacity(0.7)
            self.draw_annotation(painter, self.current_annotation, scaled_pixmap, x, y)
        
        if self.temp_polygon:
            painter.setOpacity(1.0)
            pen = QPen(self.class_colors.get(self.current_class, QColor(255, 0, 0)), 2)
            painter.setPen(pen)
            scaled_points = [QPoint(
                int(p.x() * self.zoom_level) + x,
                int(p.y() * self.zoom_level) + y
            ) for p in self.temp_polygon]
            for i in range(len(scaled_points) - 1):
                painter.drawLine(scaled_points[i], scaled_points[i + 1])
            for p in scaled_points:
                painter.drawEllipse(p, 3, 3)

    def draw_annotation(self, painter, ann, pixmap, offset_x, offset_y):
        color = self.class_colors.get(ann.get('class', 0), QColor(255, 0, 0))
        pen = QPen(color, 2)
        painter.setPen(pen)
        
        if ann['type'] == 'bbox':
            x1 = int(ann['x1'] * self.zoom_level) + offset_x
            y1 = int(ann['y1'] * self.zoom_level) + offset_y
            x2 = int(ann['x2'] * self.zoom_level) + offset_x
            y2 = int(ann['y2'] * self.zoom_level) + offset_y
            painter.drawRect(QRect(QPoint(x1, y1), QPoint(x2, y2)))
            
            painter.setOpacity(0.3)
            brush = QBrush(color)
            painter.setBrush(brush)
            painter.drawRect(QRect(QPoint(x1, y1), QPoint(x2, y2)))
            painter.setOpacity(1.0)

    def wheelEvent(self, event):
        if event.modifiers() == Qt.ControlModifier:
            delta = event.angleDelta().y()
            if delta > 0:
                self.zoom_level *= 1.1
            else:
                self.zoom_level /= 1.1
            self.zoom_level = max(0.1, min(10.0, self.zoom_level))
            self.update()
        else:
            super().wheelEvent(event)

    def zoom_in(self):
        self.zoom_level *= 1.2
        self.update()

    def zoom_out(self):
        self.zoom_level /= 1.2
        self.update()

    def reset_zoom(self):
        self.zoom_level = 1.0
        self.pan_offset = QPoint(0, 0)
        self.update()

    def undo(self):
        if self.annotations:
            self.annotations.pop()
            self.update()

    def clear_all(self):
        self.annotations = []
        self.update()


class MedicalImageAnnotator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_image_path = None
        self.current_image_index = 0
        self.image_paths = []
        self.annotations = {}
        self.output_format = "coco"
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("Medical Image Annotation Tool - BRISC Brain Tumor Dataset")
        self.setGeometry(100, 100, 1400, 900)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel, 1)
        
        self.canvas = Canvas()
        self.canvas.status_update.connect(self.update_status)
        main_layout.addWidget(self.canvas, 4)
        
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel, 1)
        
        self.create_menu_bar()
        self.create_toolbar()
        self.create_status_bar()
        
    def create_left_panel(self):
        panel = QWidget()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        load_group = QGroupBox("Load Data")
        load_layout = QVBoxLayout()
        
        self.btn_load_image = QPushButton("Load Single Image")
        self.btn_load_image.clicked.connect(self.load_single_image)
        load_layout.addWidget(self.btn_load_image)
        
        self.btn_load_folder = QPushButton("Load Folder")
        self.btn_load_folder.clicked.connect(self.load_folder)
        load_layout.addWidget(self.btn_load_folder)
        
        load_group.setLayout(load_layout)
        layout.addWidget(load_group)
        
        file_list_group = QGroupBox("Image List")
        file_list_layout = QVBoxLayout()
        self.file_list = QListWidget()
        self.file_list.currentItemChanged.connect(self.on_file_selected)
        file_list_layout.addWidget(self.file_list)
        file_list_group.setLayout(file_list_layout)
        layout.addWidget(file_list_group)
        
        nav_group = QGroupBox("Navigation")
        nav_layout = QHBoxLayout()
        self.btn_prev = QPushButton("< Prev")
        self.btn_prev.clicked.connect(self.prev_image)
        self.btn_next = QPushButton("Next >")
        self.btn_next.clicked.connect(self.next_image)
        nav_layout.addWidget(self.btn_prev)
        nav_layout.addWidget(self.btn_next)
        nav_group.setLayout(nav_layout)
        layout.addWidget(nav_group)
        
        layout.addStretch()
        return panel
    
    def create_right_panel(self):
        panel = QWidget()
        panel.setMaximumWidth(250)
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        tool_group = QGroupBox("Tools")
        tool_layout = QVBoxLayout()
        
        self.btn_bbox = QPushButton("Bounding Box")
        self.btn_bbox.setCheckable(True)
        self.btn_bbox.setChecked(True)
        self.btn_bbox.clicked.connect(lambda: self.set_tool("bbox"))
        tool_layout.addWidget(self.btn_bbox)
        
        self.btn_polygon = QPushButton("Polygon")
        self.btn_polygon.setCheckable(True)
        self.btn_polygon.clicked.connect(lambda: self.set_tool("polygon"))
        tool_layout.addWidget(self.btn_polygon)
        
        self.btn_brush = QPushButton("Brush")
        self.btn_brush.setCheckable(True)
        self.btn_brush.clicked.connect(lambda: self.set_tool("brush"))
        tool_layout.addWidget(self.btn_brush)
        
        self.btn_pan = QPushButton("Pan")
        self.btn_pan.setCheckable(True)
        self.btn_pan.clicked.connect(lambda: self.set_tool("pan"))
        tool_layout.addWidget(self.btn_pan)
        
        tool_group.setLayout(tool_layout)
        layout.addWidget(tool_group)
        
        class_group = QGroupBox("Class")
        class_layout = QVBoxLayout()
        self.class_combo = QComboBox()
        for i, name in Canvas().class_names.items():
            self.class_combo.addItem(f"{i}: {name}", i)
        self.class_combo.currentIndexChanged.connect(self.on_class_changed)
        class_layout.addWidget(self.class_combo)
        class_group.setLayout(class_layout)
        layout.addWidget(class_group)
        
        zoom_group = QGroupBox("Zoom")
        zoom_layout = QVBoxLayout()
        zoom_btn_layout = QHBoxLayout()
        self.btn_zoom_in = QPushButton("+")
        self.btn_zoom_in.clicked.connect(self.canvas.zoom_in)
        self.btn_zoom_out = QPushButton("-")
        self.btn_zoom_out.clicked.connect(self.canvas.zoom_out)
        self.btn_reset_zoom = QPushButton("Reset")
        self.btn_reset_zoom.clicked.connect(self.canvas.reset_zoom)
        zoom_btn_layout.addWidget(self.btn_zoom_in)
        zoom_btn_layout.addWidget(self.btn_zoom_out)
        zoom_btn_layout.addWidget(self.btn_reset_zoom)
        zoom_layout.addLayout(zoom_btn_layout)
        zoom_group.setLayout(zoom_layout)
        layout.addWidget(zoom_group)
        
        edit_group = QGroupBox("Edit")
        edit_layout = QVBoxLayout()
        self.btn_undo = QPushButton("Undo")
        self.btn_undo.clicked.connect(self.canvas.undo)
        edit_layout.addWidget(self.btn_undo)
        
        self.btn_clear = QPushButton("Clear All")
        self.btn_clear.clicked.connect(self.canvas.clear_all)
        edit_layout.addWidget(self.btn_clear)
        edit_group.setLayout(edit_layout)
        layout.addWidget(edit_group)
        
        export_group = QGroupBox("Export")
        export_layout = QVBoxLayout()
        
        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("Format:"))
        self.format_combo = QComboBox()
        self.format_combo.addItems(["coco", "yolo", "custom"])
        export_layout.addLayout(format_layout)
        
        self.btn_new_session = QPushButton("New Session")
        self.btn_new_session.clicked.connect(self.new_session)
        export_layout.addWidget(self.btn_new_session)
        
        self.btn_export = QPushButton("Export Annotations")
        self.btn_export.clicked.connect(self.export_annotations)
        export_layout.addWidget(self.btn_export)
        
        self.btn_save_mask = QPushButton("Save Mask")
        self.btn_save_mask.clicked.connect(self.save_mask)
        export_layout.addWidget(self.btn_save_mask)
        
        export_group.setLayout(export_layout)
        layout.addWidget(export_group)
        
        layout.addStretch()
        return panel
    
    def create_menu_bar(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("File")
        file_menu.addAction("Load Image", self.load_single_image, "Ctrl+O")
        file_menu.addAction("Load Folder", self.load_folder, "Ctrl+Shift+O")
        file_menu.addSeparator()
        file_menu.addAction("Export Annotations", self.export_annotations, "Ctrl+S")
        file_menu.addAction("Load Annotations", self.load_annotations, "Ctrl+L")
        file_menu.addSeparator()
        file_menu.addAction("Exit", self.close, "Ctrl+Q")
        
        edit_menu = menubar.addMenu("Edit")
        edit_menu.addAction("Undo", self.canvas.undo, "Ctrl+Z")
        edit_menu.addAction("Clear All", self.canvas.clear_all)
        
        view_menu = menubar.addMenu("View")
        view_menu.addAction("Zoom In", self.canvas.zoom_in, "Ctrl++")
        view_menu.addAction("Zoom Out", self.canvas.zoom_out, "Ctrl+-")
        view_menu.addAction("Reset Zoom", self.canvas.reset_zoom, "Ctrl+0")
        
        help_menu = menubar.addMenu("Help")
        help_menu.addAction("About", self.show_about)
        help_menu.addAction("Shortcuts", self.show_shortcuts)
    
    def create_toolbar(self):
        toolbar = QToolBar()
        self.addToolBar(toolbar)
        
        toolbar.addAction("Load", self.load_single_image)
        toolbar.addAction("Export", self.export_annotations)
        toolbar.addSeparator()
        toolbar.addAction("Zoom+", self.canvas.zoom_in)
        toolbar.addAction("Zoom-", self.canvas.zoom_out)
    
    def create_status_bar(self):
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.status_label = QLabel("Ready")
        self.statusBar.addWidget(self.status_label)
        self.info_label = QLabel("")
        self.statusBar.addPermanentWidget(self.info_label)
    
    def set_tool(self, tool):
        self.canvas.set_tool(tool)
        self.btn_bbox.setChecked(tool == "bbox")
        self.btn_polygon.setChecked(tool == "polygon")
        self.btn_brush.setChecked(tool == "brush")
        self.btn_pan.setChecked(tool == "pan")
        self.update_status(f"Tool: {tool.capitalize()}")
    
    def on_class_changed(self, index):
        class_id = self.class_combo.itemData(index)
        self.canvas.set_class(class_id)
    
    def load_single_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Load Image", "", 
            "Images (*.png *.jpg *.jpeg *.bmp *.dcm);;All Files (*)"
        )
        if path:
            self.current_image_path = path
            self.canvas.set_image(path)
            self.load_annotations_for_current()
            self.update_status(f"Loaded: {os.path.basename(path)}")
    
    def load_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder:
            extensions = ['.png', '.jpg', '.jpeg', '.bmp']
            self.image_paths = []
            for f in os.listdir(folder):
                if any(f.lower().endswith(ext) for ext in extensions):
                    self.image_paths.append(os.path.join(folder, f))
            
            self.image_paths.sort()
            self.file_list.clear()
            self.file_list.addItems([os.path.basename(p) for p in self.image_paths])
            
            if self.image_paths:
                self.file_list.setCurrentRow(0)
            self.update_status(f"Loaded {len(self.image_paths)} images from folder")
    
    def on_file_selected(self, item):
        if item:
            index = self.file_list.currentRow()
            if 0 <= index < len(self.image_paths):
                self.current_image_path = self.image_paths[index]
                self.current_image_index = index
                self.canvas.set_image(self.current_image_path)
                self.load_annotations_for_current()
                self.update_status(f"Image {index + 1}/{len(self.image_paths)}: {item.text()}")
    
    def prev_image(self):
        if self.image_paths and self.current_image_index > 0:
            self.file_list.setCurrentRow(self.current_image_index - 1)
    
    def next_image(self):
        if self.image_paths and self.current_image_index < len(self.image_paths) - 1:
            self.file_list.setCurrentRow(self.current_image_index + 1)
    
    def load_annotations_for_current(self):
        if self.current_image_path:
            base_name = os.path.splitext(os.path.basename(self.current_image_path))[0]
            annotation_file = os.path.join(
                os.path.dirname(self.current_image_path),
                f"{base_name}_annotations.json"
            )
            if os.path.exists(annotation_file):
                with open(annotation_file, 'r') as f:
                    data = json.load(f)
                    self.canvas.annotations = data.get('annotations', [])
                    self.annotations[self.current_image_path] = data
    
    def save_annotations(self):
        if self.current_image_path:
            base_name = os.path.splitext(os.path.basename(self.current_image_path))[0]
            export_format = self.format_combo.currentText()
            class_id = self.canvas.current_class
            class_name = self.canvas.class_names.get(class_id, 'Unknown')
            
            bbox = None
            if self.canvas.annotations and self.canvas.annotations[-1]['type'] == 'bbox':
                ann = self.canvas.annotations[-1]
                bbox = [ann['x1'], ann['y1'], ann['x2'], ann['y2']]
            
            data = {
                'image_path': self.current_image_path,
                'class': class_name,
                'class_id': class_id,
                'annotations': self.canvas.annotations,
                'bbox': bbox
            }
            
            save_folder = os.path.join("annotations", export_format)
            os.makedirs(save_folder, exist_ok=True)
            
            annotation_file = os.path.join(save_folder, f"{base_name}_annotations.json")
            with open(annotation_file, 'w') as f:
                json.dump(data, f, indent=2)
            self.annotations[self.current_image_path] = data
            self.update_status(f"Saved: {base_name}_annotations.json")
            
            self.save_annotated_image(export_format)
    
    def save_annotated_image(self, export_format):
        if self.current_image_path and self.canvas.annotations:
            from PIL import Image, ImageDraw, ImageFont
            
            img = Image.open(self.current_image_path).convert('RGB')
            draw = ImageDraw.Draw(img)
            
            for ann in self.canvas.annotations:
                if ann['type'] == 'bbox':
                    color = (255, 0, 0)
                    draw.rectangle([
                        ann['x1'], ann['y1'], ann['x2'], ann['y2']
                    ], outline=color, width=3)
            
            base_name = os.path.splitext(os.path.basename(self.current_image_path))[0]
            save_folder = os.path.join("annotations", export_format)
            os.makedirs(save_folder, exist_ok=True)
            annotated_file = os.path.join(save_folder, f"{base_name}_annotated.jpg")
            img.save(annotated_file)
            self.update_status(f"Saved: {base_name}_annotated.jpg")
    
    def load_annotations(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Load Annotations", "", "JSON Files (*.json);;All Files (*)"
        )
        if path:
            with open(path, 'r') as f:
                self.annotations = json.load(f)
            self.update_status(f"Loaded {len(self.annotations)} annotations")
    
    def new_session(self):
        reply = QMessageBox.question(
            self, 'New Session',
            'This will clear ALL saved annotations. Continue?',
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.annotations = {}
            self.canvas.clear_all()
            self.update_status("New session started - annotations cleared")
            QMessageBox.information(self, "New Session", "All annotations cleared. Start fresh!")
    
    def export_annotations(self):
        current_class = self.canvas.current_class
        export_format = self.format_combo.currentText()
        
        if not self.canvas.annotations and current_class != 3:
            QMessageBox.warning(self, "No Annotations", "No annotations to export. Draw a bounding box first!")
            return
        
        if current_class == 3:
            no_tumor_data = {
                'image_path': self.current_image_path,
                'class': 'no_tumor',
                'class_id': 3,
                'annotations': [],
                'bbox': None,
                'note': 'No tumor present - healthy brain scan'
            }
            self.annotations[self.current_image_path] = no_tumor_data
        else:
            self.save_annotations()
        
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if folder:
            format_folder = os.path.join(folder, export_format)
            os.makedirs(format_folder, exist_ok=True)
            
            output_path = os.path.join(format_folder, "annotations_export.json")
            
            all_annotations = []
            for img_path, ann_data in self.annotations.items():
                all_annotations.append({
                    'image': img_path,
                    'class': ann_data.get('class', 'unknown'),
                    'class_id': ann_data.get('class_id', 0),
                    'annotations': ann_data.get('annotations', []),
                    'bbox': ann_data.get('bbox')
                })
            
            with open(output_path, 'w') as f:
                json.dump(all_annotations, f, indent=2)
            
            self.update_status(f"Exported {len(all_annotations)} annotations to {format_folder}")
            QMessageBox.information(self, "Export Complete", f"Annotations exported to:\n{format_folder}")
    
    def save_mask(self):
        if self.current_image_path and self.canvas.annotations:
            from PIL import Image, ImageDraw
            
            img = Image.open(self.current_image_path)
            mask = Image.new('L', img.size, 0)
            draw = ImageDraw.Draw(mask)
            
            class_colors = {i: (i * 25) % 256 for i in range(256)}
            
            for ann in self.canvas.annotations:
                if ann['type'] == 'bbox':
                    color = class_colors.get(ann['class'], 255)
                    draw.rectangle([
                        ann['x1'], ann['y1'], ann['x2'], ann['y2']
                    ], fill=color)
            
            base_name = os.path.splitext(os.path.basename(self.current_image_path))[0]
            mask_file = os.path.join(
                os.path.dirname(self.current_image_path),
                f"{base_name}_mask.png"
            )
            mask.save(mask_file)
            self.update_status(f"Saved mask: {mask_file}")
    
    def update_status(self, message):
        self.status_label.setText(message)
    
    def show_about(self):
        QMessageBox.about(self, "About", 
            "Medical Image Annotation Tool\n\n"
            "Designed for NPC MRI Dataset annotation\n"
            "Supports: Bounding Box, Polygon, Brush tools\n"
            "Export formats: COCO, YOLO, Custom JSON"
        )
    
    def show_shortcuts(self):
        shortcuts = """
Keyboard Shortcuts:
Ctrl+O: Load Image
Ctrl+Shift+O: Load Folder
Ctrl+S: Export Annotations
Ctrl+Z: Undo
Ctrl++: Zoom In
Ctrl+-: Zoom Out
Ctrl+0: Reset Zoom
        """
        QMessageBox.information(self, "Shortcuts", shortcuts)
    
    def closeEvent(self, event):
        if self.canvas.annotations:
            reply = QMessageBox.question(
                self, 'Save Changes?',
                'Do you want to save annotations before closing?',
                QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel
            )
            if reply == QMessageBox.Save:
                self.export_annotations()
                event.accept()
            elif reply == QMessageBox.Discard:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = MedicalImageAnnotator()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
