import os
import sys
import json
from pathlib import Path

import torch
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from torch.utils.data import DataLoader
from torchvision import transforms, datasets
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
    classification_report,
)

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
from src.classification.model import BrainTumorClassifier


def load_model(model_path, device):
    checkpoint = torch.load(model_path, map_location=device)
    model = BrainTumorClassifier(
        num_classes=len(checkpoint["classes"]),
        model_name=checkpoint["model_name"],
    )
    model.load_state_dict(checkpoint["model_state_dict"])
    model = model.to(device)
    model.eval()
    return model, checkpoint


def get_test_loader(data_dir, batch_size=32):
    test_dir = os.path.join(data_dir, "classification_task", "test")
    transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    def is_valid_image(path):
        return path.lower().endswith(('.jpg', '.jpeg', '.png')) and '_mask' not in path

    test_dataset = datasets.ImageFolder(root=test_dir, transform=transform, is_valid_file=is_valid_image)
    print(f"Test set classes: {test_dataset.classes}")
    print(f"Total test images: {len(test_dataset)}")
    for cls in test_dataset.classes:
        count = len(os.listdir(os.path.join(test_dir, cls)))
        print(f"  {cls}: {count}")
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False, num_workers=0)
    return test_loader, test_dataset.classes


def evaluate(model, test_loader, device):
    all_preds = []
    all_labels = []
    all_probs = []

    with torch.no_grad():
        for images, labels in test_loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            probs = torch.softmax(outputs, dim=1)
            _, predicted = torch.max(outputs, 1)
            all_preds.extend(predicted.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())
            all_probs.extend(probs.cpu().numpy())

    return np.array(all_labels), np.array(all_preds), np.array(all_probs)


def plot_confusion_matrix(cm, classes, save_path):
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=classes,
        yticklabels=classes,
    )
    plt.title("Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("True")
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"Confusion matrix saved to {save_path}")


def plot_training_history(history_path, save_dir):
    with open(history_path) as f:
        history = json.load(f)

    epochs = range(1, len(history["train_loss"]) + 1)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    axes[0].plot(epochs, history["train_loss"], "b-", label="Train Loss")
    axes[0].plot(epochs, history["val_loss"], "r-", label="Val Loss")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Loss")
    axes[0].set_title("Training and Validation Loss")
    axes[0].legend()
    axes[0].grid(True)

    axes[1].plot(epochs, history["val_accuracy"], "g-", label="Val Accuracy")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Accuracy")
    axes[1].set_title("Validation Accuracy")
    axes[1].legend()
    axes[1].grid(True)

    plt.tight_layout()
    plt.savefig(os.path.join(save_dir, "training_plots.png"), dpi=150)
    plt.close()
    print(f"Training plots saved to {save_dir}/training_plots.png")


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    output_dir = "outputs/classification"
    model_path = os.path.join(output_dir, "best_model.pth")
    history_path = os.path.join(output_dir, "training_history.json")

    if not os.path.exists(model_path):
        print(f"Model not found at {model_path}. Run train.py first.")
        return

    if os.path.exists(history_path):
        plot_training_history(history_path, output_dir)

    model, checkpoint = load_model(model_path, device)
    print(f"Loaded model from epoch {checkpoint['epoch']} with val accuracy: {checkpoint['val_accuracy']:.4f}")

    test_loader, classes = get_test_loader("data", batch_size=32)

    y_true, y_pred, y_probs = evaluate(model, test_loader, device)

    accuracy = accuracy_score(y_true, y_pred)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="weighted"
    )
    precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro"
    )

    cm = confusion_matrix(y_true, y_pred)

    print("\n" + "=" * 50)
    print("TEST SET EVALUATION RESULTS")
    print("=" * 50)
    print(f"Test Accuracy:       {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"Weighted Precision:  {precision:.4f}")
    print(f"Weighted Recall:     {recall:.4f}")
    print(f"Weighted F1-Score:   {f1:.4f}")
    print(f"Macro Precision:     {precision_macro:.4f}")
    print(f"Macro Recall:        {recall_macro:.4f}")
    print(f"Macro F1-Score:      {f1_macro:.4f}")
    print("-" * 50)

    print("\nPer-Class Classification Report:")
    print(classification_report(y_true, y_pred, target_names=classes, digits=4))
    print("=" * 50)

    plot_confusion_matrix(cm, classes, os.path.join(output_dir, "confusion_matrix.png"))

    results = {
        "test_accuracy": float(accuracy),
        "weighted_precision": float(precision),
        "weighted_recall": float(recall),
        "weighted_f1": float(f1),
        "macro_precision": float(precision_macro),
        "macro_recall": float(recall_macro),
        "macro_f1": float(f1_macro),
        "classes": classes,
        "best_val_accuracy": checkpoint["val_accuracy"],
    }
    with open(os.path.join(output_dir, "test_results.json"), "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nResults saved to {output_dir}/test_results.json")


if __name__ == "__main__":
    main()
