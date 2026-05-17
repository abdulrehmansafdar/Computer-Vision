import os
import numpy as np
from PIL import Image
import json

output_dir = 'CV_Project/data/samples'
os.makedirs(output_dir, exist_ok=True)

sample_configs = [
    {'name': 't1_slice_001', 'modality': 'T1', 'class': 1},
    {'name': 't2_slice_001', 'modality': 'T2', 'class': 1},
    {'name': 'ce_t1_slice_001', 'modality': 'CE-T1', 'class': 1},
    {'name': 't1_slice_002', 'modality': 'T1', 'class': 2},
    {'name': 't2_slice_002', 'modality': 'T2', 'class': 2},
]

for config in sample_configs:
    img_array = np.random.randint(0, 256, (256, 256), dtype=np.uint8)
    
    tumor_x, tumor_y = 128, 128
    tumor_r = 30
    
    y_coords, x_coords = np.ogrid[:256, :256]
    mask = (x_coords - tumor_x)**2 + (y_coords - tumor_y)**2 <= tumor_r**2
    img_array[mask] = np.clip(img_array[mask].astype(int) + 80, 0, 255).astype(np.uint8)
    
    img = Image.fromarray(img_array, mode='L')
    img.save(os.path.join(output_dir, f"{config['name']}.png"))
    
    mask_array = np.zeros((256, 256), dtype=np.uint8)
    mask_array[mask] = config['class']
    mask_img = Image.fromarray(mask_array, mode='L')
    mask_img.save(os.path.join(output_dir, f"{config['name']}_mask.png"))
    
    with open(os.path.join(output_dir, f"{config['name']}_bbox.json"), 'w') as f:
        json.dump({
            'bbox': [tumor_x - tumor_r, tumor_y - tumor_r, tumor_x + tumor_r, tumor_y + tumor_r],
            'class': config['class'],
            'modality': config['modality']
        }, f)
    
    print(f'Created: {config["name"]}.png')

metadata = {
    'dataset_name': 'NPC Sample Dataset',
    'total_samples': len(sample_configs),
    'classes': {1: 'NPC Type 1', 2: 'NPC Type 2', 3: 'NPC Type 3'},
    'modalities': ['T1', 'T2', 'CE-T1']
}

with open(os.path.join(output_dir, 'metadata.json'), 'w') as f:
    json.dump(metadata, f, indent=2)

print(f'Sample dataset created with {len(sample_configs)} images')
