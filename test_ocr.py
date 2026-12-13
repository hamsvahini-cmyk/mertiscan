from ocr_engine import load_image
import numpy as np
import pytest


def test_load_image_accepts_numpy_array():
    image = np.zeros((20, 20, 3), dtype=np.uint8)
    loaded = load_image(image)
    assert loaded.shape == image.shape


def test_load_image_rejects_unsupported_input():
    with pytest.raises(ValueError):
        load_image(object())
