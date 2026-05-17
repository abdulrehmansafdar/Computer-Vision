"""
CLI-based Medical Image Annotator (Fallback)
Tkinter-based simple annotation tool
"""

import os
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk
import numpy as np


class SimpleAnnotator:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Medical Image Annotator")
        self.root.geometry("1200x800")
        
        self.current_image = None
        self.image_path = None
        self.annotations = []
        self.current_tool = "bbox"
        self.current_class = 0
        self.class_names = {
            0: "Tumor", 1: "Edema", 2: "Necrotic Core", 
            3: "Enhancing", 4: "Background", 5: "Normal",
            6: "Lymph Node", 7: "Vessel", 8: "Other"
        }
        self.start_x = None
        self.start_y = None
        self.rect_ids = []
        self.bbox_coords = []
        
        self.setup_ui()
    
    def setup_ui(self):
        toolbar = ttk.Frame(self.root)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="Load Image", command=self.load_image).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Load Folder", command=self.load_folder).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        ttk.Label(toolbar, text="Tool:").pack(side=tk.LEFT, padx=2)
        self.tool_var = tk.StringVar(value="bbox")
        ttk.Radiobutton(toolbar, text="BBox", variable=self.tool_var, value="bbox", command=self.set_tool).pack(side=tk.LEFT)
        ttk.Radiobutton(toolbar, text="Polygon", variable=self.tool_var, value="polygon", command=self.set_tool).pack(side=tk.LEFT)
        ttk.Radiobutton(toolbar, text="Brush", variable=self.tool_var, value="brush", command=self.set_tool).pack(side=tk.LEFT)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        ttk.Label(toolbar, text="Class:").pack(side=tk.LEFT, padx=2)
        self.class_var = tk.IntVar(value=0)
        for i, name in self.class_names.items():
            ttk.Radiobutton(toolbar, text=str(i), variable=self.class_var, value=i).pack(side=tk.LEFT)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        ttk.Button(toolbar, text="Undo", command=self.undo).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Clear", command=self.clear_all).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Export", command=self.export_annotations).pack(side=tk.LEFT, padx=2)
        
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(main_container, bg="gray50", cursor="cross")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        
        info_panel = ttk.Frame(main_container, width=200)
        info_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        info_panel.pack_propagate(False)
        
        ttk.Label(info_panel, text="Annotations:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.annotation_listbox = tk.Listbox(info_panel, height=30)
        self.annotation_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.status_label = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
    
    def set_tool(self):
        self.current_tool = self.tool_var.get()
        cursor_map = {"bbox": "cross", "polygon": "crosshair", "brush": "tcross"}
        self.canvas.config(cursor=cursor_map.get(self.current_tool, "cross"))
    
    def load_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")]
        )
        if path:
            self.image_path = path
            self.current_image = Image.open(path)
            self.annotations = []
            self.display_image()
            self.status_label.config(text=f"Loaded: {os.path.basename(path)}")
    
    def load_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path = folder
            self.folder_images = [
                os.path.join(folder, f) for f in os.listdir(folder)
                if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp'))
            ]
            if self.folder_images:
                self.image_path = self.folder_images[0]
                self.current_image = Image.open(self.image_path)
                self.annotations = []
                self.display_image()
                self.status_label.config(text=f"Loaded {len(self.folder_images)} images")
    
    def display_image(self):
        if self.current_image is None:
            return
        
        display_img = self.current_image.copy()
        draw = ImageDraw.Draw(display_img)
        
        colors = ["red", "green", "blue", "yellow", "purple", "orange", "pink", "cyan", "brown"]
        
        for i, ann in enumerate(self.annotations):
            if ann['type'] == 'bbox':
                color = colors[ann['class'] % len(colors)]
                coords = ann['coords']
                draw.rectangle(coords, outline=color, width=3)
                draw.text((coords[0], coords[1]-15), f"{self.class_names.get(ann['class'], '?')}", fill=color)
        
        max_size = (800, 600)
        display_img.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        self.photo = ImageTk.PhotoImage(display_img)
        self.canvas.delete("all")
        self.canvas.create_image(400, 300, image=self.photo, anchor=tk.CENTER)
        
        self.update_annotation_list()
    
    def on_click(self, event):
        self.start_x = event.x
        self.start_y = event.y
        
        if self.current_tool == "bbox":
            self.temp_id = self.canvas.create_rectangle(
                self.start_x, self.start_y, self.start_x, self.start_y,
                outline="red", width=2
            )
    
    def on_drag(self, event):
        if self.current_tool == "bbox" and hasattr(self, 'temp_id'):
            self.canvas.coords(self.temp_id, self.start_x, self.start_y, event.x, event.y)
    
    def on_release(self, event):
        if self.current_tool == "bbox" and hasattr(self, 'temp_id'):
            x1 = min(self.start_x, event.x)
            y1 = min(self.start_y, event.y)
            x2 = max(self.start_x, event.x)
            y2 = max(self.start_y, event.y)
            
            if abs(x2-x1) > 5 and abs(y2-y1) > 5:
                self.annotations.append({
                    'type': 'bbox',
                    'class': self.class_var.get(),
                    'coords': (x1, y1, x2, y2)
                })
                self.display_image()
                self.status_label.config(text=f"Added bbox (class {self.class_var.get()})")
    
    def undo(self):
        if self.annotations:
            self.annotations.pop()
            self.display_image()
    
    def clear_all(self):
        self.annotations = []
        self.display_image()
    
    def update_annotation_list(self):
        self.annotation_listbox.delete(0, tk.END)
        for i, ann in enumerate(self.annotations):
            class_name = self.class_names.get(ann['class'], 'Unknown')
            self.annotation_listbox.insert(tk.END, f"{i+1}. {ann['type']} - {class_name}")
    
    def export_annotations(self):
        if not self.annotations:
            messagebox.showwarning("No Annotations", "No annotations to export.")
            return
        
        output_dir = filedialog.askdirectory(title="Select Output Folder")
        if output_dir:
            base_name = os.path.splitext(os.path.basename(self.image_path))[0]
            output_path = os.path.join(output_dir, f"{base_name}_annotations.json")
            
            data = {
                'image_path': self.image_path,
                'annotations': self.annotations,
                'class_names': self.class_names
            }
            
            with open(output_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            messagebox.showinfo("Export Complete", f"Saved to {output_path}")
            self.status_label.config(text=f"Exported to {output_path}")


def main():
    root = tk.Tk()
    app = SimpleAnnotator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
