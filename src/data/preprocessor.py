"""Image preprocessing for fundus photographs."""

from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

from ..utils import logger


class FundusPreprocessor:
    """Preprocessor for fundus photography images."""

    def __init__(
        self,
        target_size: Tuple[int, int] = (224, 224),
        normalize_mean: Tuple[float, float, float] = (0.485, 0.456, 0.406),
        normalize_std: Tuple[float, float, float] = (0.229, 0.224, 0.225),
    ):
        """
        Initialize preprocessor.

        Args:
            target_size: Target image size (width, height)
            normalize_mean: Mean values for normalization (ImageNet defaults)
            normalize_std: Std values for normalization (ImageNet defaults)
        """
        self.target_size = target_size
        self.normalize_mean = np.array(normalize_mean)
        self.normalize_std = np.array(normalize_std)

    def preprocess(self, image_path: Path, enhance: bool = False) -> np.ndarray:
        """
        Preprocess a single fundus image.

        Args:
            image_path: Path to image file
            enhance: Apply contrast enhancement

        Returns:
            Preprocessed image as numpy array (H, W, C)
        """
        # Load image
        image = Image.open(image_path).convert("RGB")

        # Optional enhancement
        if enhance:
            image = self._enhance_contrast(image)

        # Resize
        image = image.resize(self.target_size, Image.Resampling.LANCZOS)

        # Convert to numpy array and normalize to [0, 1]
        image_array = np.array(image, dtype=np.float32) / 255.0

        # Normalize using ImageNet stats (BiomedCLIP is based on CLIP which uses these)
        image_array = (image_array - self.normalize_mean) / self.normalize_std

        return image_array

    def _enhance_contrast(self, image: Image.Image, factor: float = 1.2) -> Image.Image:
        """
        Enhance contrast of fundus image.

        Args:
            image: PIL Image
            factor: Contrast enhancement factor

        Returns:
            Enhanced PIL Image
        """
        enhancer = ImageEnhance.Contrast(image)
        return enhancer.enhance(factor)

    def crop_to_circle(self, image: Image.Image) -> Image.Image:
        """
        Crop fundus image to circular region (remove black borders).

        Args:
            image: PIL Image

        Returns:
            Cropped PIL Image
        """
        # Convert to numpy for processing
        img_array = np.array(image)

        # Find non-black pixels
        mask = img_array.sum(axis=2) > 30  # Threshold for black pixels

        # Find bounding box
        coords = np.argwhere(mask)
        if len(coords) == 0:
            return image

        y0, x0 = coords.min(axis=0)
        y1, x1 = coords.max(axis=0) + 1

        # Crop
        cropped = image.crop((x0, y0, x1, y1))
        return cropped

    def augment(self, image_array: np.ndarray) -> np.ndarray:
        """
        Apply data augmentation (for training data).

        Args:
            image_array: Preprocessed image array

        Returns:
            Augmented image array
        """
        # Convert back to PIL for augmentation
        # Denormalize first
        denorm_array = (image_array * self.normalize_std) + self.normalize_mean
        denorm_array = np.clip(denorm_array * 255, 0, 255).astype(np.uint8)
        image = Image.fromarray(denorm_array)

        # Random horizontal flip
        if np.random.rand() > 0.5:
            image = ImageOps.mirror(image)

        # Random rotation (small angles)
        angle = np.random.uniform(-10, 10)
        image = image.rotate(angle, resample=Image.Resampling.BILINEAR)

        # Random brightness
        brightness_factor = np.random.uniform(0.9, 1.1)
        enhancer = ImageEnhance.Brightness(image)
        image = enhancer.enhance(brightness_factor)

        # Convert back to normalized array
        image_array = np.array(image, dtype=np.float32) / 255.0
        image_array = (image_array - self.normalize_mean) / self.normalize_std

        return image_array
