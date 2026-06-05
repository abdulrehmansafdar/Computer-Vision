import os
import sys
import json
import time
from pathlib import Path
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from tqdm import tqdm

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))

from src.segmentation.model import get_model
from src.segmentation.data import create_dataloaders


def dice_loss(pred, target, smooth=1e-6):
    pred = torch.sigmoid(pred)
    pred = pred.view(-1)
    target = target.view(-1)
    intersection = (pred * target).sum()
    dice = (2. * intersection + smooth) / (pred.sum() + target.sum() + smooth)
    return 1 - dice


def train_one_epoch(model, loader, criterion, optimizer, device):
    model.train()
    total_loss = 0
    pbar = tqdm(loader, desc='Train')
    for images, masks in pbar:
        images, masks = images.to(device), masks.to(device)
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, masks) + dice_loss(outputs, masks)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * images.size(0)
        pbar.set_postfix({'loss': f'{loss.item():.4f}'})
    return total_loss / len(loader.dataset)


def validate(model, loader, criterion, device):
    model.eval()
    total_loss = 0
    with torch.no_grad():
        for images, masks in loader:
            images, masks = images.to(device), masks.to(device)
            outputs = model(images)
            loss = criterion(outputs, masks) + dice_loss(outputs, masks)
            total_loss += loss.item() * images.size(0)
    return total_loss / len(loader.dataset)


def train(config=None):
    if config is None:
        config = {
            'data_dir': 'data/segmentation_task',
            'img_size': 512,
            'batch_size': 8,
            'epochs': 30,
            'lr': 1e-4,
            'device': 'cuda' if torch.cuda.is_available() else 'cpu',
            'output_dir': 'outputs/segmentation',
            'num_workers': 0,
        }

    device = torch.device(config['device'])
    print(f'Device: {device}')
    os.makedirs(config['output_dir'], exist_ok=True)

    train_loader, val_loader, _ = create_dataloaders(
        data_dir=config['data_dir'],
        img_size=config['img_size'],
        batch_size=config['batch_size'],
        num_workers=config['num_workers'],
    )
    print(f'Train: {len(train_loader.dataset)} | Val: {len(val_loader.dataset)}')

    model = get_model(num_classes=1, base_filters=64)
    model = model.to(device)
    print(f'Params: {sum(p.numel() for p in model.parameters()):,}')

    criterion = nn.BCEWithLogitsLoss()
    optimizer = optim.AdamW(model.parameters(), lr=config['lr'])
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', factor=0.5, patience=5
    )

    best_val_loss = float('inf')
    history = {'train_loss': [], 'val_loss': []}

    for epoch in range(1, config['epochs'] + 1):
        start = time.time()
        train_loss = train_one_epoch(model, train_loader, criterion, optimizer, device)
        val_loss = validate(model, val_loader, criterion, device)
        scheduler.step(val_loss)

        history['train_loss'].append(train_loss)
        history['val_loss'].append(val_loss)

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'val_loss': val_loss,
                'config': config,
            }, os.path.join(config['output_dir'], 'best_model.pth'))

        elapsed = time.time() - start
        print(f'Epoch {epoch}/{config["epochs"]} | '
              f'Train Loss: {train_loss:.4f} | Val Loss: {val_loss:.4f} | '
              f'Time: {elapsed:.1f}s')

    with open(os.path.join(config['output_dir'], 'history.json'), 'w') as f:
        json.dump(history, f, indent=2)

    print(f'\nBest val loss: {best_val_loss:.4f}')
    print(f'Model saved: {config["output_dir"]}/best_model.pth')


if __name__ == '__main__':
    train()
