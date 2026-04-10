"""
Image Utilities
---------------
Helpers for image normalization, augmentation, and conversion.
"""

import numpy as np
import cv2


def normalize_per_channel(img: np.ndarray) -> np.ndarray:
    """Normalize each channel to [0, 1] independently."""
    img = img.astype(np.float32)
    out = np.zeros_like(img)
    for c in range(img.shape[0]):
        ch = img[c]
        out[c] = (ch - ch.min()) / (ch.max() - ch.min() + 1e-8)
    return out


def histogram_equalize(img: np.ndarray) -> np.ndarray:
    """Apply histogram equalization to enhance contrast."""
    if img.ndim == 3 and img.shape[0] == 3:
        # CHW format
        img = img.transpose(1, 2, 0)
    img_uint8 = (img * 255).astype(np.uint8)
    yuv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2YUV)
    yuv[:, :, 0] = cv2.equalizeHist(yuv[:, :, 0])
    return cv2.cvtColor(yuv, cv2.COLOR_YUV2RGB)


def resize(img: np.ndarray, size: int = 512) -> np.ndarray:
    """Resize an image to (size x size)."""
    return cv2.resize(img, (size, size), interpolation=cv2.INTER_LINEAR)


def augment_basic(img: np.ndarray, mask: np.ndarray) -> tuple:
    """Apply basic augmentation: random flips and rotations."""
    if np.random.rand() > 0.5:
        img = np.flip(img, axis=-1).copy()
        mask = np.flip(mask, axis=-1).copy()
    if np.random.rand() > 0.5:
        img = np.flip(img, axis=-2).copy()
        mask = np.flip(mask, axis=-2).copy()
    k = np.random.randint(0, 4)
    img = np.rot90(img, k, axes=(-2, -1)).copy()
    mask = np.rot90(mask, k, axes=(-2, -1)).copy()
    return img, mask
