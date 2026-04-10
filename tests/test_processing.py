"""
Tests for Member 2 - Processing & ML
"""

import pytest
import numpy as np


def test_unet_builds():
    """U-Net model must build without errors."""
    import sys
    sys.path.insert(0, "member2_processing/ml_model")
    try:
        from unet_architecture import build_unet
        model = build_unet()
        assert model is not None
        n_params = sum(p.numel() for p in model.parameters())
        assert n_params > 1_000_000, "Model seems too small"
    except ImportError as e:
        pytest.skip(f"Skipping: {e}")


def test_iou_calculation():
    """IoU should compute correctly for known inputs."""
    import sys
    sys.path.insert(0, "member2_processing/ml_model")
    try:
        from evaluate import compute_iou
        pred = np.ones((10, 10), dtype=np.uint8)
        gt = np.ones((10, 10), dtype=np.uint8)
        assert compute_iou(pred, gt) == pytest.approx(1.0)

        pred = np.zeros((10, 10), dtype=np.uint8)
        assert compute_iou(pred, gt) == pytest.approx(0.0, abs=1e-6)
    except ImportError as e:
        pytest.skip(f"Skipping: {e}")


def test_normalize_per_channel():
    """Normalization should produce values in [0, 1]."""
    import sys
    sys.path.insert(0, "member2_processing/utils")
    try:
        from image_utils import normalize_per_channel
        img = np.random.rand(3, 256, 256) * 255
        normalized = normalize_per_channel(img)
        assert normalized.min() >= 0.0
        assert normalized.max() <= 1.0
    except ImportError as e:
        pytest.skip(f"Skipping: {e}")


def test_f1_metric():
    """F1 should be 1.0 for perfect predictions."""
    import sys
    sys.path.insert(0, "member2_processing/ml_model")
    try:
        from evaluate import compute_f1
        pred = np.array([[1, 0], [0, 1]], dtype=np.uint8)
        gt = np.array([[1, 0], [0, 1]], dtype=np.uint8)
        precision, recall, f1 = compute_f1(pred, gt)
        assert f1 == pytest.approx(1.0, abs=1e-3)
    except ImportError as e:
        pytest.skip(f"Skipping: {e}")
