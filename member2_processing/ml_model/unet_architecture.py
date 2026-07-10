import segmentation_models_pytorch as smp
import torch.nn as nn

def build_unet(encoder: str='resnet34', encoder_weights: str='imagenet', in_channels: int=3, classes: int=1) -> nn.Module:
    model = smp.Unet(encoder_name=encoder, encoder_weights=encoder_weights, in_channels=in_channels, classes=classes, activation=None)
    return model

def get_loss():
    return smp.losses.DiceLoss(mode='binary') + nn.BCEWithLogitsLoss()
if __name__ == '__main__':
    model = build_unet()
    n_params = sum((p.numel() for p in model.parameters()))
    print(f' U-Net built — {n_params:,} parameters')
