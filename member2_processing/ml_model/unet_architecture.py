"""
U-Net Architecture for Road Segmentation
-----------------------------------------
Built on the segmentation_models_pytorch library for ease of use.
"""

import segmentation_models_pytorch as smp
import torch.nn as nn


def build_unet(encoder: str = "resnet34",
               encoder_weights: str = "imagenet",
               in_channels: int = 3,
               classes: int = 1) -> nn.Module:
    """
    Build a U-Net model for binary road segmentation.

    Args:
        encoder: Backbone encoder ('resnet34', 'efficientnet-b0', etc.)
        encoder_weights: Pretrained weights ('imagenet' or None)
        in_channels: Number of input channels (3 for RGB)
        classes: Number of output classes (1 for binary)
    """
    model = smp.Unet(
        encoder_name=encoder,
        encoder_weights=encoder_weights,
        in_channels=in_channels,
        classes=classes,
        activation=None,   # Logits; sigmoid applied externally
    )
    return model


def get_loss():
    """Combined Dice + BCE loss for stable road segmentation training."""
    return smp.losses.DiceLoss(mode="binary") + nn.BCEWithLogitsLoss()


if __name__ == "__main__":
    model = build_unet()
    n_params = sum(p.numel() for p in model.parameters())
    print(f"✅ U-Net built — {n_params:,} parameters")
