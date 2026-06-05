import os
import sys
import json
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from PIL import Image
from tqdm import tqdm

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

from src.segmentation.model import get_model
from src.segmentation.data import BRISCSegDataset, create_dataloaders, TUMOR_LABELS


def dice_coefficient(pred_mask, gt_mask, smooth=1e-6):
    pred = pred_mask.reshape(-1).float()
    gt = gt_mask.reshape(-1).float()
    intersection = (pred * gt).sum()
    return (2. * intersection + smooth) / (pred.sum() + gt.sum() + smooth)


def iou_score(pred_mask, gt_mask, smooth=1e-6):
    pred = pred_mask.reshape(-1).float()
    gt = gt_mask.reshape(-1).float()
    intersection = (pred * gt).sum()
    union = pred.sum() + gt.sum() - intersection
    return (intersection + smooth) / (union + smooth)


def evaluate(model, loader, device):
    model.eval()
    dice_scores = []
    iou_scores = []

    with torch.no_grad():
        for images, masks in tqdm(loader, desc='Evaluating'):
            images, masks = images.to(device), masks.to(device)
            outputs = model(images)
            probs = torch.sigmoid(outputs)
            preds = (probs > 0.5).float()

            for i in range(len(preds)):
                dice = dice_coefficient(preds[i], masks[i])
                iou = iou_score(preds[i], masks[i])
                dice_scores.append(dice.item())
                iou_scores.append(iou.item())

    metrics = {
        'dice_mean': float(np.mean(dice_scores)),
        'dice_std': float(np.std(dice_scores)),
        'dice_min': float(np.min(dice_scores)),
        'dice_max': float(np.max(dice_scores)),
        'iou_mean': float(np.mean(iou_scores)),
        'iou_std': float(np.std(iou_scores)),
        'iou_min': float(np.min(iou_scores)),
        'iou_max': float(np.max(iou_scores)),
        'num_samples': len(dice_scores),
    }

    return metrics


def run_evaluation(config=None):
    if config is None:
        config = {
            'data_dir': 'data/segmentation_task',
            'img_size': 512,
            'batch_size': 8,
            'device': 'cuda' if torch.cuda.is_available() else 'cpu',
            'model_path': 'outputs/segmentation/best_model.pth',
            'output_dir': 'outputs/segmentation',
            'num_workers': 0,
        }

    device = torch.device(config['device'])
    print(f'Device: {device}')

    model = get_model(num_classes=1, base_filters=64)
    checkpoint = torch.load(config['model_path'], map_location=device)
    model.load_state_dict(checkpoint['model_state_dict'])
    model = model.to(device)
    print(f'Loaded: {config["model_path"]}')

    _, _, test_loader = create_dataloaders(
        data_dir=config['data_dir'],
        img_size=config['img_size'],
        batch_size=config['batch_size'],
        num_workers=config['num_workers'],
    )
    print(f'Test samples: {len(test_loader.dataset)}')

    metrics = evaluate(model, test_loader, device)

    print('\n======= Segmentation Results =======')
    print(f'Dice:  {metrics["dice_mean"]:.4f} ± {metrics["dice_std"]:.4f}')
    print(f'Range: [{metrics["dice_min"]:.4f}, {metrics["dice_max"]:.4f}]')
    print(f'IoU:   {metrics["iou_mean"]:.4f} ± {metrics["iou_std"]:.4f}')
    print(f'Range: [{metrics["iou_min"]:.4f}, {metrics["iou_max"]:.4f}]')

    os.makedirs(config['output_dir'], exist_ok=True)
    with open(os.path.join(config['output_dir'], 'test_results.json'), 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f'Results saved: {config["output_dir"]}/test_results.json')

    return metrics


if __name__ == '__main__':
    run_evaluation()
