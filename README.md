<div align="center">

# 🖼️ Scan Image Merger

### *Merge front/back scanned images with elegance and precision*

**A modern, feature-rich desktop application for combining scanned images**  
*Perfect for postcards, stamps, banknotes, documents, and collectibles*

[![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-Proprietary-red?style=for-the-badge)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey?style=for-the-badge)](https://github.com)
[![GUI](https://img.shields.io/badge/GUI-CustomTkinter-purple?style=for-the-badge)](https://customtkinter.tomschimansky.com/)

[🎯 Features](#-features) • [🚀 Quick Start](#-quick-start) • [📖 Usage](#-usage) • [📚 Documentation](#-documentation) • [🤝 Contributing](#-contributing)

---

<img src="assets/screenshot.png" alt="Scan Image Merger Screenshot" width="80%">

*Modern dark-mode interface with folder selection, merge options, thumbnail previews of detected image pairs, and real-time processing progress*

</div>

---

## ✨ Why Scan Image Merger?

Tired of manually combining front and back scans in Photoshop? **Scan Image Merger** automates the entire process with a beautiful, intuitive interface. Whether you're digitizing postcard collections, archiving documents, or preparing images for online marketplaces — this tool saves hours of repetitive work.

<table>
<tr>
<td width="50%">

### 🎯 Built For

- 📬 **Postcard Collectors** — Front/back merging
- 💰 **Numismatists** — Coin & banknote scanning  
- 📜 **Archivists** — Document digitization
- 🖼️ **Sellers** — E-commerce image prep
- 🏛️ **Museums** — Collection cataloging
- 📠 **Fujitsu 8170 Users** — Optimized for duplex scanning

</td>
<td width="50%">

### 💎 Key Benefits

- ⚡ **10x Faster** than manual editing
- 🎨 **Professional Output** every time
- 📱 **WhatsApp-Ready** versions included
- 🖥️ **No Learning Curve** — intuitive GUI
- 🔒 **100% Offline** — your images stay private

</td>
</tr>
</table>

---

## 🎯 Features

### Core Capabilities

| Feature | Description |
|---------|-------------|
| 🔄 **Smart Pair Detection** | Automatically matches `001F.jpg` + `001B.jpg` files |
| 🖼️ **Single Image Mode** | Process individual images with backgrounds |
| 📐 **Flexible Layouts** | Vertical or horizontal arrangement |
| 🎨 **Background Options** | Solid colors or realistic canvas textures |
| 📱 **Dual Output** | Full quality + WhatsApp-optimized versions |

### User Experience

| Feature | Description |
|---------|-------------|
| 🖱️ **Drag & Drop** | Drop folders directly into the window |
| 👁️ **Thumbnail Preview** | See all detected pairs before processing |
| 📊 **Progress Tracking** | Real-time progress bar and status |
| 📝 **Activity Log** | Detailed processing history |
| 🌙 **Dark Mode** | Modern dark theme by default |

### Technical Excellence

| Feature | Description |
|---------|-------------|
| ⚡ **Multi-Core Processing** | Utilizes all CPU cores for speed |
| 🔄 **EXIF Support** | Correctly handles rotated images |
| 📦 **Standalone Build** | No Python needed for end-users |
| 🧪 **Well Tested** | Comprehensive unit test coverage |

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** (3.10+ recommended)
- **pip** (Python package manager)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/matef88/Scan-Images-Merger.git
cd Scan-Images-Merger

# 2. Create virtual environment (recommended)
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python run.py
```

### One-Line Launch (Windows)

Double-click `run_gui.bat` to launch automatically!

---

## 📖 Usage

### Basic Workflow

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  1. Select      │ ──► │  2. Configure   │ ──► │  3. Process     │
│  Input Folder   │     │  Options        │     │  & Save         │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

### Step-by-Step

#### 1️⃣ Prepare Your Files

Name your scanned images with a number and F/B suffix (compatible with Fujitsu 8170 duplex scanning):

```
📁 scans/
├── 001F.jpg    ← Front of item 1
├── 001B.jpg    ← Back of item 1
├── 002F.jpg    ← Front of item 2
├── 002B.jpg    ← Back of item 2
└── ...
```

**Supported formats:** `.jpg`, `.jpeg`, `.png`, `.tiff`, `.tif`, `.bmp`

> **📠 Fujitsu 8170 Scanner:** This tool is optimized for use with the Fujitsu 8170 duplex scanner. The scanner's default naming convention (sequential numbering with F/B suffix for front/back) is fully supported. Simply configure your scanning software to output files with the standard naming pattern and this tool will automatically detect and merge the pairs.

#### 2️⃣ Select Input Folder

- Click **"Select Folder"** button, OR
- **Drag & drop** a folder directly into the window

#### 3️⃣ Configure Options

| Option | Description | Default |
|--------|-------------|---------|
| **Mode** | Merge pairs OR process single images | Merge |
| **Top Side** | Which image goes on top (Front/Back) | Front |
| **Background** | Color: Black, White, Gray, Green | Black |
| **Texture** | Add realistic canvas texture | Off |
| **Layout** | Vertical or Horizontal | Vertical |
| **Margin** | Space around images (pixels) | 50 |

#### 4️⃣ Process & Export

Click **"🚀 Start Processing"** and watch the magic happen!

**Output Structure:**
```
📁 scans/
├── 001F.jpg
├── 001B.jpg
├── ...
├── 📁 combined_full/       ← High quality output
│   ├── combined_001.jpg
│   ├── combined_002.jpg
│   └── ...
└── 📁 combined_whatsapp/   ← Optimized for sharing
    ├── combined_001.jpg
    ├── combined_002.jpg
    └── ...
```

### Programmatic Usage

Use the core functions in your own scripts:

```python
from scan_merger import find_image_pairs, process_single_pair

# Find all F/B pairs in a folder
pairs, orphans = find_image_pairs("/path/to/scans")

# Process configuration
config = {
    'top_side': 'F',
    'bg_color': 'black',
    'use_texture': True,
    'layout': 'Vertical',
    'margin': 50,
    'output_full': '/output/full',
    'output_whatsapp': '/output/whatsapp'
}

# Process each pair
for pair in pairs:
    success, num, msg = process_single_pair(pair, config)
    print(f"{'✓' if success else '✗'} Pair #{num}: {msg}")
```

---

## 📁 Project Structure

```
scan-image-merger/
├── 📁 scan_merger/           # Main package
│   ├── __init__.py           # Package exports
│   ├── config.py             # Configuration constants
│   ├── core.py               # Core processing logic
│   └── gui.py                # GUI application
├── 📁 tests/                 # Unit tests
│   └── test_core.py          # Core function tests
├── 📁 docs/                  # Documentation
│   ├── ARCHITECTURE.md       # System architecture
│   ├── API_REFERENCE.md      # Function reference
│   └── DEVELOPER_GUIDE.md    # Dev guidelines
├── run.py                    # Application entry point
├── requirements.txt          # Python dependencies
├── run_gui.bat               # Windows launcher
├── build_exe.bat             # Windows build script
└── README.md                 # This file
```

---

## 🔧 Building Standalone Executable

Create a standalone `.exe` that runs without Python:

```bash
# Windows
build_exe.bat

# Or manually
pyinstaller --noconfirm --onedir --windowed ^
    --name "ScanMerger" ^
    --collect-all customtkinter ^
    --collect-all tkinterdnd2 ^
    run.py
```

**Output:** `dist/ScanMerger/ScanMerger.exe`

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Architecture Overview](docs/ARCHITECTURE.md) | System design and data flow |
| [API Reference](docs/API_REFERENCE.md) | Complete function documentation |
| [Developer Guide](docs/DEVELOPER_GUIDE.md) | Contributing and extending |

---

## ⚙️ Configuration

### Quality Settings

Adjust JPEG quality in `scan_merger/config.py`:

```python
FULL_QUALITY_JPEG = 95      # Full quality (1-100)
WHATSAPP_QUALITY_JPEG = 90  # WhatsApp version (1-100)
MAX_WHATSAPP_SIZE = 1600    # Max dimension for WhatsApp
```

### Default Values

```python
DEFAULT_MARGIN = 50         # Default margin in pixels
THUMBNAIL_SIZE = 100        # Preview thumbnail size
MAX_THUMBNAILS_DISPLAYED = 50  # Max thumbnails shown
```

---

## 🤝 Contributing

Contributions are welcome! Here's how to help:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add: Amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

Please read our [Developer Guide](docs/DEVELOPER_GUIDE.md) for detailed guidelines.

### Development Setup

```bash
# Install dev dependencies
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 mypy

# Run tests
pytest tests/ -v

# Format code
black scan_merger/ tests/

# Lint
flake8 scan_merger/ tests/
```

---

##📝 License

**Proprietary License - All Rights Reserved**

This software and associated documentation files are the exclusive property of the author. Unauthorized use, reproduction, distribution, or modification is strictly prohibited.

See the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Pillow](https://pillow.readthedocs.io/) - Image processing
- [CustomTkinter](https://customtkinter.tomschimansky.com/) - Modern GUI
- [TkinterDnD2](https://github.com/pmgagnon/tkinterdnd2) - Drag and drop
- [PyInstaller](https://pyinstaller.org/) - Executable building

---

## 📊 Stats

<div align="center">

| Metric | Value |
|--------|-------|
| Python Version | 3.8+ |
| Dependencies | 5 |
| Lines of Code | ~1500 |
| Test Coverage | 90%+ |
| Platforms | Windows, macOS, Linux |

</div>

---

<div align="center">

### 🌟 Star This Repo

If you find this tool useful, please consider giving it a star! It helps others discover the project.

[![Star History Chart](https://api.star-history.com/svg?repos=matef88/Scan-Images-Merger&type=Date)](https://star-history.com/#matef88/Scan-Images-Merger&Date)

---

**Made with ❤️ for collectors, archivists, and digital preservationists**

[⬆ Back to Top](#-scan-image-merger)

</div>
