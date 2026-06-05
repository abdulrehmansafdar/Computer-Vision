import os
from pathlib import Path
from PIL import Image
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms


TUMOR_LABELS = {1, 2, 3, 4, 5, 6, 7, 8}


class BRISCSegDataset(Dataset):
    def __init__(self, img_dir, mask_dir, img_size=512, augment=False):
        self.img_dir = Path(img_dir)
        self.mask_dir = Path(mask_dir)
        self.img_size = img_size
        self.augment = augment

        self.images = sorted([
            f for f in os.listdir(self.img_dir)
            if f.lower().endswith(('.jpg', '.jpeg', '.png'))
        ])

        self.img_transform = transforms.Compose([
            transforms.Resize((img_size, img_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std=[0.229, 0.224, 0.225]),
        ])

        if augment:
            self.aug_transform = transforms.Compose([
                transforms.RandomHorizontalFlip(p=0.5),
                transforms.RandomRotation(10),
                transforms.ColorJitter(brightness=0.1, contrast=0.1),
            ])
        else:
            self.aug_transform = None

    def __len__(self):
        return len(self.images)

    def __getitem__(self, idx):
        img_name = self.images[idx]
        img_path = self.img_dir / img_name
        mask_name = img_path.stem + '.png'
        mask_path = self.mask_dir / mask_name

        img = Image.open(img_path).convert('RGB')
        mask = Image.open(mask_path).convert('L')

        img = img.resize((self.img_size, self.img_size), Image.BILINEAR)
        mask = mask.resize((self.img_size, self.img_size), Image.NEAREST)

        if self.augment and self.aug_transform:
            seed = torch.randint(0, 2 ** 32, ()).item()
            torch.manual_seed(seed)
            img = self.aug_transform(img)

        img_tensor = self.img_transform(img)

        mask_np = np.array(mask, dtype=np.uint8)
        mask_binary = np.isin(mask_np, list(TUMOR_LABELS)).astype(np.float32)
        mask_tensor = torch.from_numpy(mask_binary).unsqueeze(0)

        return img_tensor, mask_tensor


def create_dataloaders(data_dir='data/segmentation_task', img_size=512,
                       batch_size=8, num_workers=0):
    train_img_dir = os.path.join(data_dir, 'train', 'images')
    train_mask_dir = os.path.join(data_dir, 'train', 'masks')
    test_img_dir = os.path.join(data_dir, 'test', 'images')
    test_mask_dir = os.path.join(data_dir, 'test', 'masks')

    train_dataset = BRISCSegDataset(
        train_img_dir, train_mask_dir, img_size=img_size, augment=True
    )

    val_size = int(0.15 * len(train_dataset))
    train_size = len(train_dataset) - val_size
    train_ds, val_ds = torch.utils.data.random_split(
        train_dataset, [train_size, val_size],
        generator=torch.Generator().manual_seed(42)
    )

    test_dataset = BRISCSegDataset(
        test_img_dir, test_mask_dir, img_size=img_size, augment=False
    )

    train_loader = DataLoader(train_ds, batch_size=batch_size,
                              shuffle=True, num_workers=num_workers)
    val_loader = DataLoader(val_ds, batch_size=batch_size,
                            shuffle=False, num_workers=num_workers)
    test_loader = DataLoader(test_dataset, batch_size=batch_size,
                             shuffle=False, num_workers=num_workers)

    return train_loader, val_loader, test_loader
