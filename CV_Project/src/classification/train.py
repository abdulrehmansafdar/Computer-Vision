import os
import sys
import time
import json
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import transforms, datasets
from tqdm import tqdm

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
from src.classification.model import BrainTumorClassifier


def get_data_loaders(data_dir, batch_size=32, val_split=0.2):
    train_dir = os.path.join(data_dir, "classification_task", "train")

    train_transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.1, contrast=0.1),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    val_transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    def is_valid_image(path):
        return path.lower().endswith(('.jpg', '.jpeg', '.png')) and '_mask' not in path

    full_dataset = datasets.ImageFolder(root=train_dir, transform=train_transform, is_valid_file=is_valid_image)

    classes = full_dataset.classes
    print(f"Classes: {classes}")
    print(f"Total training images: {len(full_dataset)}")

    class_counts = {}
    for idx in range(len(full_dataset)):
        _, label = full_dataset[idx]
        class_name = classes[label]
        class_counts[class_name] = class_counts.get(class_name, 0) + 1
    for c in classes:
        print(f"  {c}: {class_counts.get(c, 0)}")

    val_size = int(val_split * len(full_dataset))
    train_size = len(full_dataset) - val_size
    train_dataset, val_dataset = torch.utils.data.random_split(
        full_dataset, [train_size, val_size],
        generator=torch.Generator().manual_seed(42)
    )

    val_dataset.dataset.transform = val_transform

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=0)

    return train_loader, val_loader, classes


def validate(model, val_loader, criterion, device):
    model.eval()
    running_loss = 0.0
    correct = 0
    total = 0

    with torch.no_grad():
        for images, labels in val_loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            loss = criterion(outputs, labels)
            running_loss += loss.item() * images.size(0)
            _, predicted = torch.max(outputs, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()

    avg_loss = running_loss / total
    accuracy = correct / total
    return avg_loss, accuracy


def train(config):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    data_dir = config.get("data_dir", "data")
    batch_size = config.get("batch_size", 32)
    num_epochs = config.get("num_epochs", 30)
    learning_rate = config.get("learning_rate", 1e-4)
    model_name = config.get("model_name", "resnet50")
    output_dir = config.get("output_dir", "outputs/classification")

    os.makedirs(output_dir, exist_ok=True)

    train_loader, val_loader, classes = get_data_loaders(
        data_dir, batch_size=batch_size
    )
    num_classes = len(classes)

    model = BrainTumorClassifier(num_classes=num_classes, model_name=model_name)
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="min", factor=0.5, patience=5
    )

    history = {
        "train_loss": [],
        "val_loss": [],
        "val_accuracy": [],
        "epoch_times": [],
    }
    best_val_acc = 0.0

    for epoch in range(1, num_epochs + 1):
        epoch_start = time.time()

        model.train()
        running_loss = 0.0
        correct = 0
        total = 0

        pbar = tqdm(train_loader, desc=f"Epoch {epoch}/{num_epochs}")
        for images, labels in pbar:
            images, labels = images.to(device), labels.to(device)

            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            _, predicted = torch.max(outputs, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()

            pbar.set_postfix({"loss": f"{loss.item():.4f}"})

        train_loss = running_loss / total
        train_acc = correct / total

        val_loss, val_acc = validate(model, val_loader, criterion, device)
        scheduler.step(val_loss)

        epoch_time = time.time() - epoch_start
        history["train_loss"].append(train_loss)
        history["val_loss"].append(val_loss)
        history["val_accuracy"].append(val_acc)
        history["epoch_times"].append(epoch_time)

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            torch.save(
                {
                    "epoch": epoch,
                    "model_state_dict": model.state_dict(),
                    "optimizer_state_dict": optimizer.state_dict(),
                    "val_accuracy": val_acc,
                    "classes": classes,
                    "model_name": model_name,
                },
                os.path.join(output_dir, "best_model.pth"),
            )

        history["best_val_accuracy"] = best_val_acc
        history["classes"] = classes
        history["model_name"] = model_name
        with open(os.path.join(output_dir, "training_history.json"), "w") as f:
            json.dump(history, f, indent=2)

        print(
            f"  Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.4f} | "
            f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.4f} | "
            f"Time: {epoch_time:.1f}s"
        )

    history["best_val_accuracy"] = best_val_acc
    history["classes"] = classes
    history["model_name"] = model_name
    history["config"] = config

    with open(os.path.join(output_dir, "training_history.json"), "w") as f:
        json.dump(history, f, indent=2)

    print(f"\nTraining complete! Best validation accuracy: {best_val_acc:.4f}")
    print(f"Model saved to {output_dir}/best_model.pth")
    return history


if __name__ == "__main__":
    config = {
        "data_dir": "data",
        "batch_size": 32,
        "num_epochs": 30,
        "learning_rate": 1e-4,
        "model_name": "resnet50",
        "output_dir": "outputs/classification",
    }
    train(config)
