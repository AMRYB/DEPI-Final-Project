"""
Model Evaluation
----------------
Computes IoU, F1, Precision, Recall against ground truth and logs to MLflow.
"""

import torch
import numpy as np
import mlflow


def compute_iou(pred: np.ndarray, gt: np.ndarray) -> float:
    """Intersection over Union."""
    intersection = np.logical_and(pred, gt).sum()
    union = np.logical_or(pred, gt).sum()
    return intersection / (union + 1e-8)


def compute_f1(pred: np.ndarray, gt: np.ndarray) -> tuple:
    """Returns (precision, recall, f1)."""
    tp = np.logical_and(pred, gt).sum()
    fp = np.logical_and(pred, np.logical_not(gt)).sum()
    fn = np.logical_and(np.logical_not(pred), gt).sum()
    precision = tp / (tp + fp + 1e-8)
    recall = tp / (tp + fn + 1e-8)
    f1 = 2 * precision * recall / (precision + recall + 1e-8)
    return precision, recall, f1


def evaluate_model(model, dataloader, device, threshold: float = 0.5):
    """Evaluate model on a validation set."""
    model.eval()
    ious, f1s, precisions, recalls = [], [], [], []

    with torch.no_grad():
        for imgs, masks in dataloader:
            imgs, masks = imgs.to(device), masks.to(device)
            logits = model(imgs)
            probs = torch.sigmoid(logits).cpu().numpy()
            preds = (probs > threshold).astype(np.uint8)
            gts = masks.cpu().numpy().astype(np.uint8)

            for p, g in zip(preds, gts):
                ious.append(compute_iou(p, g))
                pr, rc, f1 = compute_f1(p, g)
                precisions.append(pr)
                recalls.append(rc)
                f1s.append(f1)

    metrics = {
        "iou": float(np.mean(ious)),
        "f1": float(np.mean(f1s)),
        "precision": float(np.mean(precisions)),
        "recall": float(np.mean(recalls)),
    }

    mlflow.log_metrics(metrics)
    print(f"📊 Evaluation Metrics: {metrics}")
    return metrics
