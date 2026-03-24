# API Reference

Complete reference for all public functions and classes in the Scan Image Merger package.

## 📦 Module: `scan_merger`

Main package module. Import core functions directly from the package.

```python
import scan_merger
from scan_merger import process_single_pair, find_image_pairs
```

### Package Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `__version__` | `str` | Package version string (e.g., "1.0.0") |
| `__author__` | `str` | Package author information |

---

## 🎨 Constants

### `GREEN_COLOR`

```python
GREEN_COLOR: str = "#317142"
```

Standard green color hex code used for stamp backgrounds.

**Usage:**
```python
from scan_merger import GREEN_COLOR

# Use as background color
config = {'bg_color': GREEN_COLOR, ...}
```

---

## 📷 Image Processing Functions

### `fix_image_orientation()`

```python
def fix_image_orientation(image: Image.Image) -> Image.Image
```

Apply EXIF orientation tag to the image if present. Some images have orientation metadata that needs to be applied to display correctly.

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `image` | `PIL.Image.Image` | PIL Image object to process |

**Returns:**
- `PIL.Image.Image`: Image with orientation corrected, or original if no EXIF data present

**Example:**
```python
from PIL import Image
from scan_merger import fix_image_orientation

img = Image.open("photo.jpg")
img = fix_image_orientation(img)
```

---

### `resize_for_whatsapp()`

```python
def resize_for_whatsapp(
    image: Image.Image,
    max_size: int = 1600
) -> Image.Image
```

Resize image to be suitable for WhatsApp sharing. Scales the image so its longest side equals `max_size` while maintaining aspect ratio.

**Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `image` | `PIL.Image.Image` | required | PIL Image object to resize |
| `max_size` | `int` | `1600` | Maximum dimension in pixels |

**Returns:**
- `PIL.Image.Image`: Resized image copy, or original if already within limits

**Example:**
```python
from scan_merger import resize_for_whatsapp

img = Image.open("large_photo.jpg")
wa_img = resize_for_whatsapp(img, max_size=1600)
wa_img.save("photo_whatsapp.jpg", quality=90)
```

---

### `create_realistic_texture()`

```python
def create_realistic_texture(
    size: Tuple[int, int],
    base_color_str: str
) -> Image.Image
```

Create a realistic fabric/canvas texture with noise overlay. Generates a textured background that simulates the appearance of fabric or canvas material.

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `size` | `Tuple[int, int]` | Output dimensions as `(width, height)` |
| `base_color_str` | `str` | Color string (hex, name, or RGB) |

**Returns:**
- `PIL.Image.Image`: RGB image with texture applied

**Color Formats Supported:**
- Hex: `"#317142"`, `"#FFF"`
- Named: `"black"`, `"white"`, `"green"`
- RGB: `"rgb(49, 113, 66)"`

**Example:**
```python
from scan_merger import create_realistic_texture

# Create green textured background
texture = create_realistic_texture((800, 600), "#317142")
texture.save("background.jpg")
```

**Note:** Uses NumPy for optimal performance if available, otherwise falls back to pure Python (slower).

---

## 🔍 File Discovery Functions

### `find_image_pairs()`

```python
def find_image_pairs(
    folder_path: str
) -> Tuple[List[ImagePair], List[str]]
```

Scan folder for front/back image pairs based on naming convention. Looks for images with a number followed by 'F' or 'B' suffix (e.g., "001F.jpg" and "001B.jpg").

> **Note:** This naming convention is compatible with Fujitsu 8170 duplex scanner output.

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `folder_path` | `str` | Path to folder containing images |

**Returns:**
- `Tuple[List[ImagePair], List[str]]`: A tuple containing:
  - `List[ImagePair]`: Complete pairs found (see ImagePair structure below)
  - `List[str]`: Orphan numbers (pairs with only one side)

**ImagePair Structure:**
```python
{
    'num': str,   # Pair number (e.g., "001")
    'F': str,     # Path to front image
    'B': str      # Path to back image
}
```

**Example:**
```python
from scan_merger import find_image_pairs

pairs, orphans = find_image_pairs("/path/to/scans")

for pair in pairs:
    print(f"Pair #{pair['num']}")
    print(f"  Front: {pair['F']}")
    print(f"  Back: {pair['B']}")

if orphans:
    print(f"Orphans found: {orphans}")
```

**Supported File Types:** `.jpg`, `.jpeg`, `.png`, `.tiff`, `.tif`, `.bmp`

---

### `find_single_images()`

```python
def find_single_images(folder_path: str) -> List[str]
```

Scan folder for all supported image files.

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `folder_path` | `str` | Path to folder containing images |

**Returns:**
- `List[str]`: List of image file paths, sorted naturally

**Example:**
```python
from scan_merger import find_single_images

images = find_single_images("/path/to/scans")
print(f"Found {len(images)} images")

for img_path in images:
    print(img_path)
```

---

## ⚙️ Processing Functions

### `process_single_image()`

```python
def process_single_image(
    image_path: str,
    config: SingleImageConfig
) -> ProcessingResult
```

Process a single image with margin and background. Creates a canvas with the specified background, centers the image with margin, and saves both full-quality and WhatsApp-optimized versions.

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `image_path` | `str` | Path to source image file |
| `config` | `SingleImageConfig` | Processing configuration (see below) |

**SingleImageConfig Structure:**
```python
{
    'margin': int,           # Border size in pixels
    'bg_color': str,         # Background color (name or hex)
    'use_texture': bool,     # Use textured background
    'output_full': str,      # Output folder for full-quality
    'output_whatsapp': str   # Output folder for WhatsApp version
}
```

**Returns:**
- `ProcessingResult`: Tuple of `(success: bool, filename: str, message: str)`

**Example:**
```python
from scan_merger import process_single_image

config = {
    'margin': 50,
    'bg_color': 'black',
    'use_texture': False,
    'output_full': '/output/full',
    'output_whatsapp': '/output/whatsapp'
}

success, filename, message = process_single_image("photo.jpg", config)

if success:
    print(f"✓ Processed: {filename}")
else:
    print(f"✗ Failed: {message}")
```

**Output Files:**
- Full quality: `{output_full}/processed_{original_name}`
- WhatsApp: `{output_whatsapp}/processed_{original_name}`

---

### `process_single_pair()`

```python
def process_single_pair(
    pair_info: ImagePair,
    config: ProcessingConfig
) -> ProcessingResult
```

Process a pair of front/back images into a single merged image. Arranges them based on layout setting, applies background, and saves both quality versions.

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `pair_info` | `ImagePair` | Pair information (see below) |
| `config` | `ProcessingConfig` | Processing configuration (see below) |

**ImagePair Structure:**
```python
{
    'num': str,  # Pair identifier
    'F': str,    # Path to front image
    'B': str     # Path to back image
}
```

**ProcessingConfig Structure:**
```python
{
    'top_side': str,         # 'F' for front on top, 'B' for back on top
    'bg_color': str,         # Background color (name or hex)
    'use_texture': bool,     # Use textured background
    'layout': str,           # 'Vertical' or 'Horizontal'
    'margin': int,           # Border size in pixels
    'output_full': str,      # Output folder for full-quality
    'output_whatsapp': str   # Output folder for WhatsApp version
}
```

**Returns:**
- `ProcessingResult`: Tuple of `(success: bool, pair_number: str, message: str)`

**Example:**
```python
from scan_merger import process_single_pair

pair = {
    'num': '001',
    'F': '/scans/001F.jpg',
    'B': '/scans/001B.jpg'
}

config = {
    'top_side': 'F',
    'bg_color': '#317142',
    'use_texture': True,
    'layout': 'Vertical',
    'margin': 50,
    'output_full': '/output/full',
    'output_whatsapp': '/output/whatsapp'
}

success, num, message = process_single_pair(pair, config)

if success:
    print(f"✓ Pair #{num} processed")
else:
    print(f"✗ Pair #{num} failed: {message}")
```

**Output Files:**
- Full quality: `{output_full}/combined_{num}.jpg`
- WhatsApp: `{output_whatsapp}/combined_{num}.jpg`

---

## 🖥️ GUI Classes

### `ModernMergerApp`

```python
class ModernMergerApp(ctk.CTk)
```

Main GUI application class. Provides a modern interface for image merging with drag-and-drop, thumbnail previews, and batch processing.

**Usage:**
```python
from scan_merger.gui import ModernMergerApp

app = ModernMergerApp()
app.mainloop()
```

**Key Methods:**

| Method | Description |
|--------|-------------|
| `_select_folder()` | Opens folder selection dialog |
| `_validate_folder(path)` | Scans folder and updates UI |
| `_refresh_thumbnails()` | Reloads thumbnail display |
| `_start_processing_thread()` | Initiates batch processing |
| `_log(message)` | Appends message to log area |

### `SuccessDialog`

```python
class SuccessDialog(ctk.CTkToplevel)
```

Dialog displayed upon processing completion.

**Parameters:**

| Name | Type | Description |
|------|------|-------------|
| `parent` | `ctk.CTk` | Parent window |
| `count` | `int` | Number of successfully processed items |
| `folder_path` | `str` | Path to output folder |

---

## 📝 Type Definitions

### `ImagePair`

```python
class ImagePair(TypedDict):
    num: str   # Pair identifier
    F: str     # Front image path
    B: str     # Back image path
```

### `ProcessingConfig`

```python
class ProcessingConfig(TypedDict):
    top_side: str         # 'F' or 'B'
    bg_color: str         # Color string
    use_texture: bool     # Enable texture
    layout: str           # 'Vertical' or 'Horizontal'
    margin: int           # Pixels
    output_full: str      # Full quality output path
    output_whatsapp: str  # WhatsApp output path
```

### `SingleImageConfig`

```python
class SingleImageConfig(TypedDict):
    margin: int           # Pixels
    bg_color: str         # Color string
    use_texture: bool     # Enable texture
    output_full: str      # Full quality output path
    output_whatsapp: str  # WhatsApp output path
```

### `ProcessingResult`

```python
ProcessingResult = Tuple[bool, str, str]
# (success, identifier, message)
```

---

## 🔧 Configuration Module

### `scan_merger.config`

Access configuration constants:

```python
from scan_merger.config import (
    APP_NAME,
    APP_VERSION,
    DEFAULT_MARGIN,
    MAX_WHATSAPP_SIZE,
    FULL_QUALITY_JPEG,
    WHATSAPP_QUALITY_JPEG,
    SUPPORTED_IMAGE_EXTENSIONS,
    OUTPUT_FOLDER_FULL,
    OUTPUT_FOLDER_WHATSAPP,
    THUMBNAIL_SIZE,
    THUMBNAIL_COLUMNS,
    MAX_THUMBNAILS_DISPLAYED,
)
```

| Constant | Type | Default | Description |
|----------|------|---------|-------------|
| `APP_NAME` | str | "Scan Image Merger" | Application name |
| `APP_VERSION` | str | "1.0.0" | Version string |
| `DEFAULT_MARGIN` | int | 50 | Default margin in pixels |
| `MAX_WHATSAPP_SIZE` | int | 1600 | Max dimension for WhatsApp |
| `FULL_QUALITY_JPEG` | int | 95 | JPEG quality (full) |
| `WHATSAPP_QUALITY_JPEG` | int | 90 | JPEG quality (WhatsApp) |
| `THUMBNAIL_SIZE` | int | 100 | Thumbnail max dimension |
| `MAX_THUMBNAILS_DISPLAYED` | int | 50 | Max thumbnails shown |
