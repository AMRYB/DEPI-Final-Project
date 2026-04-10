"""
Training Script for U-Net Road Segmentation
--------------------------------------------
Trains the model on labeled tiles and logs the run to MLflow.
"""

import os
import torch
from torch.utils.data import DataLoader, Dataset
import mlflow
import mlflow.pytorch
from unet_architecture import build_unet, get_loss


class RoadDataset(Dataset):
    """Dataset for paired (image, mask) tiles."""

    def __init__(self, image_dir: str, mask_dir: str, transform=None):
        self.image_dir = image_dir
        self.mask_dir = mask_dir
        self.files = sorted([f for f in os.listdir(image_dir) if f.endswith(".tif")])
        self.transform = transform

    def __len__(self):
        return len(self.files)

    def __getitem__(self, idx):
        # Load image and mask (placeholder - use rasterio in real impl)
        import numpy as np
        img = np.random.rand(3, 512, 512).astype("float32")
        mask = np.random.randint(0, 2, (1, 512, 512)).astype("float32")
        return torch.from_numpy(img), torch.from_numpy(mask)


def train(config: dict):
    """Train the U-Net model and log to MLflow."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    train_ds = RoadDataset(config["train_images"], config["train_masks"])
    val_ds = RoadDataset(config["val_images"], config["val_masks"])

    train_loader = DataLoader(train_ds, batch_size=config["batch_size"], shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=config["batch_size"])

    model = build_unet(encoder=config["encoder"]).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=config["lr"])
    loss_fn = get_loss()

    mlflow.set_experiment("road_segmentation")
    with mlflow.start_run():
        mlflow.log_params(config)

        for epoch in range(config["epochs"]):
            model.train()
            train_loss = 0
            for imgs, masks in train_loader:
                imgs, masks = imgs.to(device), masks.to(device)
                optimizer.zero_grad()
                logits = model(imgs)
                loss = loss_fn(logits, masks)
                loss.backward()
                optimizer.step()
                train_loss += loss.item()

            avg_train_loss = train_loss / len(train_loader)
            mlflow.log_metric("train_loss", avg_train_loss, step=epoch)
            print(f"Epoch {epoch+1}/{config['epochs']} — train_loss={avg_train_loss:.4f}")

        # Register model
        mlflow.pytorch.log_model(
            model, "model", registered_model_name="road_unet"
        )
        print("✅ Model registered to MLflow")


if __name__ == "__main__":
    config = {
        "train_images": "/mnt/training/images/",
        "train_masks": "/mnt/training/masks/",
        "val_images": "/mnt/validation/images/",
        "val_masks": "/mnt/validation/masks/",
        "encoder": "resnet34",
        "batch_size": 8,
        "lr": 1e-4,
        "epochs": 30,
    }
    train(config)
