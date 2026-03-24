# Architecture Overview

This document provides a comprehensive overview of the Scan Image Merger architecture, design decisions, and code organization.

## 📁 Project Structure

```
scan_merger/
├── scan_merger/           # Main package
│   ├── __init__.py        # Package exports and version
│   ├── config.py          # Configuration constants
│   ├── core.py            # Core image processing logic
│   └── gui.py             # GUI application (CustomTkinter)
├── tests/                 # Unit tests
│   ├── __init__.py
│   └── test_core.py       # Core function tests
├── docs/                  # Documentation
│   ├── ARCHITECTURE.md    # This file
│   ├── API_REFERENCE.md   # Function reference
│   └── DEVELOPER_GUIDE.md # Development guidelines
├── run.py                 # Application entry point
├── requirements.txt       # Python dependencies
├── run_gui.bat            # Windows launcher script
├── build_exe.bat          # Windows build script
└── README.md              # Project overview
```

## 🏗️ Architectural Layers

### 1. Core Layer (`core.py`)

The core layer contains all image processing logic as pure Python functions. This design enables:

- **Testability**: Functions can be unit tested without GUI dependencies
- **Reusability**: Core logic can be imported and used in scripts
- **Multiprocessing**: Pure functions can be parallelized with `ProcessPoolExecutor`

**Key Components:**

| Component | Purpose |
|-----------|---------|
| `fix_image_orientation()` | EXIF orientation correction |
| `resize_for_whatsapp()` | Image scaling for sharing |
| `create_realistic_texture()` | Fabric/canvas texture generation |
| `find_image_pairs()` | F/B pair discovery |
| `find_single_images()` | Single image discovery |
| `process_single_image()` | Single image processing pipeline |
| `process_single_pair()` | Pair merging pipeline |

### 2. Configuration Layer (`config.py`)

Centralized configuration using module-level constants:

```python
# Example configuration
GREEN_COLOR = "#317142"
DEFAULT_MARGIN = 50
MAX_WHATSAPP_SIZE = 1600
FULL_QUALITY_JPEG = 95
```

**Benefits:**
- Single source of truth for all settings
- Easy to modify without touching logic code
- Self-documenting with inline comments

### 3. GUI Layer (`gui.py`)

Modern GUI built with CustomTkinter, featuring:

- **Responsive Layout**: Grid-based with expandable preview area
- **Drag & Drop**: Optional `tkinterdnd2` integration
- **Threading**: Background processing keeps UI responsive
- **Progress Tracking**: Real-time progress bar and status updates

**Class Structure:**

```
ModernMergerApp (ctk.CTk)
├── Sidebar Components
│   ├── Folder Selection
│   ├── Mode Selection (Merge/Single)
│   ├── Merge Options (Top Side, Layout)
│   ├── Background Options (Color, Texture)
│   └── Margin Control
├── Main Area Components
│   ├── Header & Status
│   ├── Thumbnail Grid
│   ├── Progress Bar
│   ├── Start Button
│   └── Log Textbox
└── Methods
    ├── _build_sidebar()
    ├── _build_main_area()
    ├── _validate_folder()
    ├── _load_thumbnails()
    ├── _start_processing_thread()
    └── _run_process()

SuccessDialog (ctk.CTkToplevel)
└── Completion notification with "Open Folder" action
```

## 🔄 Data Flow

### Merge Mode Flow

```
┌─────────────────┐
│  User selects   │
│  input folder   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ find_image_pairs│
│ scans for F/B   │
│ matched pairs   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Display thumbs  │
│ in scrollable   │
│ grid preview    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ User clicks     │
│ "Start Process" │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ ProcessPoolExecutor                 │
│ ┌─────────────────────────────────┐ │
│ │ process_single_pair() x N       │ │
│ │  ├─ Load images                 │ │
│ │  ├─ Fix orientation             │ │
│ │  ├─ Calculate canvas            │ │
│ │  ├─ Create background           │ │
│ │  ├─ Paste images                │ │
│ │  ├─ Save full quality           │ │
│ │  └─ Save WhatsApp version       │ │
│ └─────────────────────────────────┘ │
└────────────────┬────────────────────┘
                 │
                 ▼
┌─────────────────┐
│ SuccessDialog   │
│ shows results   │
└─────────────────┘
```

### Single Mode Flow

Similar to Merge Mode, but uses `find_single_images()` and `process_single_image()` instead.

## 🔧 Design Patterns

### 1. Strategy Pattern (Background Generation)

```python
if use_texture:
    merged = create_realistic_texture(canvas_size, bg_color_val)
else:
    merged = Image.new('RGB', canvas_size, color=bg_color_val)
```

### 2. Factory Pattern (Layout Calculation)

```python
if config['layout'] == 'Vertical':
    canvas_size, img1_pos, img2_pos = _calculate_vertical_layout(...)
else:
    canvas_size, img1_pos, img2_pos = _calculate_horizontal_layout(...)
```

### 3. Observer Pattern (Progress Updates)

GUI updates are scheduled via `self.after()` to safely update UI from background threads:

```python
self.after(0, lambda: self.progress_bar.set(progress))
self.after(0, lambda: self._log(f"✓ {num}: Success"))
```

### 4. Optional Dependencies Pattern

Graceful degradation when optional packages are missing:

```python
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
    # Falls back to pure Python implementation
```

## 📊 Performance Considerations

### Multiprocessing

Image processing uses `ProcessPoolExecutor` for parallel execution:

```python
with ProcessPoolExecutor() as executor:
    futures = {executor.submit(process_func, item, config): item_id
               for item in items}
    for future in as_completed(futures):
        # Handle results as they complete
```

**Benefits:**
- Utilizes all CPU cores
- Non-blocking UI during processing
- Progress updates in real-time

### Memory Management

- Thumbnails are loaded at reduced size (100px max)
- Maximum 50 thumbnails displayed at once
- Images are processed one at a time per worker

### Texture Generation

Two implementations available:
- **NumPy**: Fast vectorized operations (recommended)
- **Pure Python**: Fallback when NumPy unavailable (slower)

## 🔒 Error Handling

### Graceful Degradation

The application handles missing optional features:

| Feature | Required | Fallback |
|---------|----------|----------|
| NumPy | No | Pure Python texture generation |
| tkinterdnd2 | No | Button-based folder selection only |

### Processing Errors

Individual processing failures don't stop the batch:

```python
try:
    # Process image
    return (True, identifier, "Success")
except Exception as e:
    return (False, identifier, str(e))  # Log and continue
```

## 🧪 Testing Strategy

Tests are organized by functionality:

- `TestImageOrientation` - EXIF handling
- `TestImageResizing` - WhatsApp optimization
- `TestTextureGeneration` - Background creation
- `TestFileDiscovery` - Pair/single image finding
- `TestImageProcessing` - Full processing pipelines
- `TestModuleImports` - Package structure validation

Run with: `python -m pytest tests/ -v`

## 🔮 Future Extensibility

The modular architecture supports easy extensions:

1. **New Output Formats**: Add to `process_single_*` functions
2. **Additional Layouts**: Add new layout calculation functions
3. **Custom Textures**: Extend `create_realistic_texture()`
4. **CLI Interface**: Import `core.py` functions directly
5. **Batch Presets**: Create config presets in `config.py`
