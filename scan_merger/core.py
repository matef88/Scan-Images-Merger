"""
Core image processing functions for the Scan Image Merger application.

This module contains all the static processing functions that can be used
independently of the GUI, making it suitable for scripting and automation.
"""

import logging
import random
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple, TypedDict, Union

from PIL import Image, ImageColor, ImageOps

from scan_merger.config import (
    DEFAULT_MARGIN,
    FULL_QUALITY_JPEG,
    GREEN_COLOR,
    MAX_WHATSAPP_SIZE,
    OUTPUT_FOLDER_FULL,
    OUTPUT_FOLDER_WHATSAPP,
    SUPPORTED_IMAGE_EXTENSIONS,
    WHATSAPP_QUALITY_JPEG,
)

# =============================================================================
# OPTIONAL DEPENDENCIES
# =============================================================================

try:
    import numpy as np
    HAS_NUMPY: bool = True
except ImportError:
    HAS_NUMPY = False
    logging.warning("numpy not found. Texture generation will use fallback (slower).")


# =============================================================================
# TYPE DEFINITIONS
# =============================================================================

class ImagePair(TypedDict):
    """Represents a matched pair of front/back images."""
    num: str
    F: str
    B: str


class ProcessingConfig(TypedDict):
    """Configuration dictionary for image processing."""
    top_side: str
    bg_color: str
    use_texture: bool
    layout: str
    margin: int
    output_full: str
    output_whatsapp: str


class SingleImageConfig(TypedDict):
    """Configuration dictionary for single image processing."""
    margin: int
    bg_color: str
    use_texture: bool
    output_full: str
    output_whatsapp: str


ProcessingResult = Tuple[bool, str, str]
"""Result tuple: (success, identifier, message)"""


# =============================================================================
# IMAGE ORIENTATION & RESIZING
# =============================================================================

def fix_image_orientation(image: Image.Image) -> Image.Image:
    """
    Apply EXIF orientation tag to the image if present.
    
    Some images have orientation metadata that needs to be applied
    to display correctly. This function handles that transformation.
    
    Args:
        image: PIL Image object to process.
        
    Returns:
        Image with orientation corrected, or original image if no
        EXIF data is present or an error occurs.
        
    Example:
        >>> img = Image.open("photo.jpg")
        >>> img = fix_image_orientation(img)
    """
    try:
        return ImageOps.exif_transpose(image)
    except Exception:
        return image


def resize_for_whatsapp(image: Image.Image, max_size: int = MAX_WHATSAPP_SIZE) -> Image.Image:
    """
    Resize image to be suitable for WhatsApp sharing.
    
    WhatsApp has file size and dimension limitations. This function
    scales the image so its longest side equals max_size while
    maintaining aspect ratio.
    
    Args:
        image: PIL Image object to resize.
        max_size: Maximum dimension in pixels. Defaults to 1600.
        
    Returns:
        Resized image copy, or original if already within limits.
        
    Example:
        >>> img = Image.open("large_photo.jpg")
        >>> wa_img = resize_for_whatsapp(img, max_size=1600)
        >>> wa_img.size  # Longest side will be 1600 or less
    """
    width, height = image.size
    
    if width <= max_size and height <= max_size:
        return image.copy()
    
    if width > height:
        new_width = max_size
        new_height = int(height * (max_size / width))
    else:
        new_height = max_size
        new_width = int(width * (max_size / height))
    
    return image.resize((new_width, new_height), Image.Resampling.LANCZOS)


# =============================================================================
# TEXTURE GENERATION
# =============================================================================

def create_realistic_texture(
    size: Tuple[int, int],
    base_color_str: str
) -> Image.Image:
    """
    Create a realistic fabric/canvas texture with noise overlay.
    
    This function generates a textured background that simulates
    the appearance of fabric or canvas material, useful for
    stamp and document presentations.
    
    Args:
        size: Tuple of (width, height) for the output image.
        base_color_str: Color string (hex, name, or RGB tuple string).
        
    Returns:
        PIL Image with texture applied.
        
    Example:
        >>> texture = create_realistic_texture((800, 600), "#317142")
        >>> texture.save("green_texture.jpg")
        
    Note:
        Uses numpy for optimal performance if available, otherwise
        falls back to pure Python implementation (slower).
    """
    width, height = size
    
    # Parse color string to RGB
    try:
        rgb_color: Tuple[int, int, int] = ImageColor.getrgb(base_color_str)
    except ValueError:
        rgb_color = (49, 113, 66)  # Default green
    
    if HAS_NUMPY:
        return _create_texture_numpy(width, height, rgb_color)
    else:
        return _create_texture_pure(width, height, rgb_color)


def _create_texture_numpy(
    width: int,
    height: int,
    rgb_color: Tuple[int, int, int]
) -> Image.Image:
    """Generate texture using numpy for optimal performance."""
    # Create base color array
    base_color_arr = np.full((height, width, 3), rgb_color, dtype=np.uint8)
    
    # Generate Gaussian noise
    noise_level = 10
    noise = np.random.normal(0, noise_level, (height, width, 3)).astype(np.int16)
    
    # Add noise and clip to valid range
    texture_arr = np.clip(
        base_color_arr.astype(np.int16) + noise,
        0, 255
    ).astype(np.uint8)
    
    return Image.fromarray(texture_arr, 'RGB')


def _create_texture_pure(
    width: int,
    height: int,
    rgb_color: Tuple[int, int, int]
) -> Image.Image:
    """Generate texture using pure Python (fallback when numpy unavailable)."""
    img = Image.new('RGB', (width, height), color=rgb_color)
    pixels = img.load()
    
    noise_level = 10
    
    for y in range(height):
        for x in range(width):
            r, g, b = rgb_color
            noise = random.randint(-noise_level, noise_level)
            
            r = max(0, min(255, r + noise))
            g = max(0, min(255, g + noise))
            b = max(0, min(255, b + noise))
            
            pixels[x, y] = (r, g, b)
    
    return img


# =============================================================================
# FILE DISCOVERY
# =============================================================================

def find_image_pairs(folder_path: str) -> Tuple[List[ImagePair], List[str]]:
    """
    Scan folder for front/back image pairs based on naming convention.
    
    The function looks for images with a number followed by 'F' or 'B'
    suffix in the filename (e.g., "001F.jpg" and "001B.jpg").
    
    Args:
        folder_path: Path to the folder containing images.
        
    Returns:
        Tuple of (complete_pairs, orphans):
        - complete_pairs: List of ImagePair dicts with 'num', 'F', 'B' keys
        - orphans: List of numbers that only have one side (F or B, not both)
        
    Example:
        >>> pairs, orphans = find_image_pairs("/path/to/scans")
        >>> for pair in pairs:
        ...     print(f"Pair {pair['num']}: {pair['F']} + {pair['B']}")
    """
    folder = Path(folder_path)
    pairs: Dict[str, Dict[str, str]] = {}
    
    if not folder.exists():
        return [], []
    
    for file in folder.iterdir():
        if file.suffix.lower() not in SUPPORTED_IMAGE_EXTENSIONS:
            continue
        
        # Match pattern: {number}{F|B}.ext
        match = re.search(r'(\d+)([FB])', file.stem, re.IGNORECASE)
        if match:
            number = match.group(1)
            side = match.group(2).upper()
            
            if number not in pairs:
                pairs[number] = {}
            pairs[number][side] = str(file)
    
    complete_pairs: List[ImagePair] = []
    orphans: List[str] = []
    
    for num, paths in pairs.items():
        if 'F' in paths and 'B' in paths:
            complete_pairs.append({
                'num': num,
                'F': paths['F'],
                'B': paths['B']
            })
        else:
            orphans.append(num)
    
    # Sort pairs by numeric value
    complete_pairs.sort(
        key=lambda x: int(x['num']) if x['num'].isdigit() else x['num']
    )
    
    return complete_pairs, orphans


def find_single_images(folder_path: str) -> List[str]:
    """
    Scan folder for all supported image files.
    
    Args:
        folder_path: Path to the folder containing images.
        
    Returns:
        List of absolute paths to image files, sorted naturally.
        
    Example:
        >>> images = find_single_images("/path/to/scans")
        >>> print(f"Found {len(images)} images")
    """
    folder = Path(folder_path)
    images: List[str] = []
    
    if not folder.exists():
        return []
    
    for file in folder.iterdir():
        if file.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS:
            images.append(str(file))
    
    images.sort()
    return images


# =============================================================================
# IMAGE PROCESSING
# =============================================================================

def _resolve_bg_color(raw_bg_color: str) -> str:
    """Resolve background color string to actual color value."""
    if raw_bg_color == "Green":
        return GREEN_COLOR
    return raw_bg_color


def process_single_image(
    image_path: str,
    config: SingleImageConfig
) -> ProcessingResult:
    """
    Process a single image with margin and background.
    
    This function:
    1. Opens and fixes image orientation
    2. Creates a canvas with the specified background
    3. Centers the image on the canvas with margin
    4. Saves both full-quality and WhatsApp-optimized versions
    
    Args:
        image_path: Path to the source image file.
        config: Processing configuration dictionary containing:
            - margin: Border size in pixels
            - bg_color: Background color (name or hex)
            - use_texture: Whether to use textured background
            - output_full: Output folder for full-quality images
            - output_whatsapp: Output folder for WhatsApp images
            
    Returns:
        Tuple of (success: bool, filename: str, message: str)
        
    Example:
        >>> config = {
        ...     'margin': 50,
        ...     'bg_color': 'black',
        ...     'use_texture': False,
        ...     'output_full': '/output/full',
        ...     'output_whatsapp': '/output/wa'
        ... }
        >>> success, name, msg = process_single_image("photo.jpg", config)
    """
    try:
        img_path = Path(image_path)
        img = Image.open(img_path)
        img = fix_image_orientation(img)
        
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        margin = config['margin']
        bg_color_val = _resolve_bg_color(config['bg_color'])
        use_texture = config['use_texture']
        
        # Calculate canvas size
        canvas_width = img.width + (margin * 2)
        canvas_height = img.height + (margin * 2)
        canvas_size = (canvas_width, canvas_height)
        img_pos = (margin, margin)
        
        # Create background
        if use_texture:
            merged = create_realistic_texture(canvas_size, bg_color_val)
        else:
            merged = Image.new('RGB', canvas_size, color=bg_color_val)
        
        merged.paste(img, img_pos)
        
        # Save full quality version
        output_full_dir = Path(config['output_full'])
        full_path = output_full_dir / f"processed_{img_path.name}"
        merged.save(full_path, 'JPEG', quality=FULL_QUALITY_JPEG)
        
        # Save WhatsApp version
        output_wa_dir = Path(config['output_whatsapp'])
        wa_path = output_wa_dir / f"processed_{img_path.name}"
        wa_img = resize_for_whatsapp(merged)
        wa_img.save(wa_path, 'JPEG', quality=WHATSAPP_QUALITY_JPEG)
        
        return (True, img_path.name, "Success")
        
    except Exception as e:
        return (False, Path(image_path).name, str(e))


def process_single_pair(pair_info: ImagePair, config: ProcessingConfig) -> ProcessingResult:
    """
    Process a pair of front/back images into a single merged image.
    
    This function:
    1. Opens both images and fixes orientation
    2. Arranges them vertically or horizontally based on config
    3. Applies background (solid color or texture)
    4. Saves both full-quality and WhatsApp-optimized versions
    
    Args:
        pair_info: Dictionary containing:
            - num: Pair identifier/number
            - F: Path to front image
            - B: Path to back image
        config: Processing configuration dictionary containing:
            - top_side: 'F' for front on top, 'B' for back on top
            - bg_color: Background color (name or hex)
            - use_texture: Whether to use textured background
            - layout: 'Vertical' or 'Horizontal' arrangement
            - margin: Border size in pixels
            - output_full: Output folder for full-quality images
            - output_whatsapp: Output folder for WhatsApp images
            
    Returns:
        Tuple of (success: bool, pair_number: str, message: str)
        
    Example:
        >>> pair = {'num': '001', 'F': '/scans/001F.jpg', 'B': '/scans/001B.jpg'}
        >>> config = {
        ...     'top_side': 'F',
        ...     'bg_color': 'black',
        ...     'use_texture': True,
        ...     'layout': 'Vertical',
        ...     'margin': 50,
        ...     'output_full': '/output/full',
        ...     'output_whatsapp': '/output/wa'
        ... }
        >>> success, num, msg = process_single_pair(pair, config)
    """
    try:
        num = pair_info['num']
        f_path = pair_info['F']
        b_path = pair_info['B']
        
        # Determine top/bottom based on config
        if config['top_side'] == 'F':
            top_path, bottom_path = f_path, b_path
        else:
            top_path, bottom_path = b_path, f_path
        
        # Load and prepare images
        img1 = Image.open(top_path)
        img2 = Image.open(bottom_path)
        img1 = fix_image_orientation(img1)
        img2 = fix_image_orientation(img2)
        
        if img1.mode != 'RGB':
            img1 = img1.convert('RGB')
        if img2.mode != 'RGB':
            img2 = img2.convert('RGB')
        
        margin = config['margin']
        bg_color_val = _resolve_bg_color(config['bg_color'])
        use_texture = config['use_texture']
        
        # Calculate canvas size and positions based on layout
        if config['layout'] == 'Vertical':
            canvas_size, img1_pos, img2_pos = _calculate_vertical_layout(
                img1, img2, margin
            )
        else:
            canvas_size, img1_pos, img2_pos = _calculate_horizontal_layout(
                img1, img2, margin
            )
        
        # Create background
        if use_texture:
            merged = create_realistic_texture(canvas_size, bg_color_val)
        else:
            merged = Image.new('RGB', canvas_size, color=bg_color_val)
        
        # Paste images
        merged.paste(img1, img1_pos)
        merged.paste(img2, img2_pos)
        
        # Save full quality version
        output_full_dir = Path(config['output_full'])
        full_path = output_full_dir / f"combined_{num}.jpg"
        merged.save(full_path, 'JPEG', quality=FULL_QUALITY_JPEG)
        
        # Save WhatsApp version
        output_wa_dir = Path(config['output_whatsapp'])
        wa_path = output_wa_dir / f"combined_{num}.jpg"
        wa_img = resize_for_whatsapp(merged)
        wa_img.save(wa_path, 'JPEG', quality=WHATSAPP_QUALITY_JPEG)
        
        return (True, num, "Success")
        
    except Exception as e:
        return (False, pair_info['num'], str(e))


def _calculate_vertical_layout(
    img1: Image.Image,
    img2: Image.Image,
    margin: int
) -> Tuple[Tuple[int, int], Tuple[int, int], Tuple[int, int]]:
    """Calculate canvas size and positions for vertical layout."""
    max_width = max(img1.width, img2.width)
    total_height = img1.height + img2.height + (margin * 3)
    
    canvas_size = (max_width + (margin * 2), total_height)
    img1_pos = ((canvas_size[0] - img1.width) // 2, margin)
    img2_pos = ((canvas_size[0] - img2.width) // 2, margin + img1.height + margin)
    
    return canvas_size, img1_pos, img2_pos


def _calculate_horizontal_layout(
    img1: Image.Image,
    img2: Image.Image,
    margin: int
) -> Tuple[Tuple[int, int], Tuple[int, int], Tuple[int, int]]:
    """Calculate canvas size and positions for horizontal layout."""
    total_width = img1.width + img2.width + (margin * 3)
    max_height = max(img1.height, img2.height)
    
    canvas_size = (total_width, max_height + (margin * 2))
    img1_pos = (margin, (canvas_size[1] - img1.height) // 2)
    img2_pos = (margin + img1.width + margin, (canvas_size[1] - img2.height) // 2)
    
    return canvas_size, img1_pos, img2_pos
