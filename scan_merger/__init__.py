"""
Scan Image Merger - A modern GUI application for merging scanned images.

This package provides functionality to merge front/back scanned images
with support for textures, multi-core processing, and thumbnail previews.
Optimized for use with Fujitsu 8170 duplex scanners.
"""

__version__ = "1.0.0"
__author__ = "matef88"

from scan_merger.core import (
    fix_image_orientation,
    resize_for_whatsapp,
    create_realistic_texture,
    find_image_pairs,
    find_single_images,
    process_single_image,
    process_single_pair,
    GREEN_COLOR,
)

__all__ = [
    "fix_image_orientation",
    "resize_for_whatsapp",
    "create_realistic_texture",
    "find_image_pairs",
    "find_single_images",
    "process_single_image",
    "process_single_pair",
    "GREEN_COLOR",
]
