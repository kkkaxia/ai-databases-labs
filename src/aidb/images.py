"""Preparing pictures for a network, and three ways to say how similar two pictures are."""

from __future__ import annotations

from collections.abc import Callable

import cv2
import numpy as np
from skimage import data

SIDE = 224
PHOTOS = {
    "portrait": data.astronaut,
    "cat": data.chelsea,
    "coffee": data.coffee,
    "rocket": data.rocket,
    "galaxies": data.hubble_deep_field,
    "tissue": data.immunohistochemistry,
    "retina": data.retina,
}


def photos() -> dict[str, np.ndarray]:
    return {name: square(read()) for name, read in PHOTOS.items()}


def square(image: np.ndarray) -> np.ndarray:
    """Cut the middle square out and scale it to 224x224."""
    rows, cols = image.shape[:2]
    side = min(rows, cols)
    top, left = (rows - side) // 2, (cols - side) // 2
    return cv2.resize(image[top : top + side, left : left + side], (SIDE, SIDE), interpolation=cv2.INTER_AREA)


def clahe(image: np.ndarray) -> np.ndarray:
    """Local histogram equalisation of brightness, colours stay."""
    lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
    lab[..., 0] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(lab[..., 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)


def otsu(image: np.ndarray) -> np.ndarray:
    """Black and white picture with the threshold chosen by Otsu's method."""
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    _, mask = cv2.threshold(gray, 0, 255, cv2.THRESH_OTSU)
    return np.dstack([mask] * 3)


def brighten(image: np.ndarray, value: int) -> np.ndarray:
    """Adding to uint8 directly would wrap around: 250 + 60 gives 54."""
    return np.clip(image.astype(int) + value, 0, 255).astype(np.uint8)


def noisy(image: np.ndarray, sigma: float = 25, seed: int = 3) -> np.ndarray:
    noise = np.random.default_rng(seed).normal(0, sigma, image.shape)
    return np.clip(image + noise, 0, 255).astype(np.uint8)


def rotate(image: np.ndarray, degrees: float) -> np.ndarray:
    matrix = cv2.getRotationMatrix2D((SIDE / 2, SIDE / 2), degrees, 1)
    return cv2.warpAffine(image, matrix, (SIDE, SIDE), borderMode=cv2.BORDER_REFLECT_101)


# (pixels stay in place?, function)
CHANGES: dict[str, tuple[bool, Callable[[np.ndarray], np.ndarray]]] = {
    "noise": (True, noisy),
    "median 5x5": (True, lambda x: cv2.medianBlur(x, 5)),
    "blur 7x7": (True, lambda x: cv2.GaussianBlur(x, (7, 7), 0)),
    "CLAHE": (True, clahe),
    "brighter by 40": (True, lambda x: brighten(x, 40)),
    "Otsu": (True, otsu),
    "shifted by 30 px": (False, lambda x: np.roll(x, 30, axis=1)),
    "turned by 25 degrees": (False, lambda x: rotate(x, 25)),
    "mirrored": (False, lambda x: x[:, ::-1].copy()),
}


def pixel_cosine(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine of the angle between two pictures written as long vectors, the measure from the lab."""
    a, b = a.astype(float).ravel(), b.astype(float).ravel()
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def centred_cosine(a: np.ndarray, b: np.ndarray) -> float:
    """The same after subtracting the mean, so that brightness alone gives no similarity."""
    return pixel_cosine(a - a.mean(), b - b.mean())


def colour_overlap(a: np.ndarray, b: np.ndarray) -> float:
    """Shared part of two colour histograms, 8 levels per channel. Positions of pixels do not matter."""
    first, second = (_histogram(x) for x in (a, b))
    return float(np.minimum(first, second).sum())


def _histogram(image: np.ndarray) -> np.ndarray:
    red, green, blue = (image.reshape(-1, 3) // 32).astype(int).T
    return np.bincount(red * 64 + green * 8 + blue, minlength=512) / red.size


MEASURES = {"pixel cosine": pixel_cosine, "centred cosine": centred_cosine, "colour overlap": colour_overlap}


def nearest(image: np.ndarray, library: dict[str, np.ndarray], measure: Callable) -> str:
    """Name of the most similar picture in the library."""
    return max(library, key=lambda name: measure(image, library[name]))
