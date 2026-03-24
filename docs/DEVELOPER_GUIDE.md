# Developer Guide

This guide covers everything you need to know to develop, extend, and contribute to Scan Image Merger.

## 🚀 Getting Started

### Prerequisites

- **Python 3.8+** (3.10+ recommended)
- **pip** (Python package manager)
- **Git** (for version control)
- **Virtual environment** (recommended)

### Development Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/matef88/Scan-Images-Merger.git
   cd Scan-Images-Merger
   ```

2. **Create virtual environment:**
   ```bash
   # Windows
   python -m venv .venv
   .venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install development dependencies:**
   ```bash
   pip install pytest pytest-cov black flake8 mypy
   ```

5. **Run the application:**
   ```bash
   python run.py
   ```

---

## 🧪 Testing

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ -v --cov=scan_merger --cov-report=html

# Run specific test file
python -m pytest tests/test_core.py -v

# Run specific test class
python -m pytest tests/test_core.py::TestImageProcessing -v
```

### Test Structure

```
tests/
├── __init__.py
└── test_core.py
    ├── TestImageOrientation
    ├── TestImageResizing
    ├── TestTextureGeneration
    ├── TestFileDiscovery
    ├── TestImageProcessing
    └── TestModuleImports
```

### Writing New Tests

Follow the existing test structure:

```python
from unittest import TestCase
from PIL import Image
from scan_merger.core import your_function

class TestYourFeature(TestCase):
    """Tests for your feature."""
    
    def setUp(self):
        """Set up test fixtures."""
        pass
    
    def tearDown(self):
        """Clean up after tests."""
        pass
    
    def test_something(self):
        """Test description."""
        # Arrange
        input_data = ...
        
        # Act
        result = your_function(input_data)
        
        # Assert
        self.assertEqual(result, expected)
```

---

## 📝 Code Style

### Formatting with Black

We use [Black](https://black.readthedocs.io/) for code formatting:

```bash
# Format all files
black scan_merger/ tests/

# Check without modifying
black --check scan_merger/ tests/
```

### Linting with Flake8

```bash
# Run linter
flake8 scan_merger/ tests/

# With specific max line length
flake8 --max-line-length=88 scan_merger/ tests/
```

### Type Checking with MyPy

```bash
# Run type checker
mypy scan_merger/
```

### Code Style Guidelines

1. **Use type hints** for all function parameters and returns:
   ```python
   def process_image(path: str, size: Tuple[int, int]) -> Image.Image:
       ...
   ```

2. **Write docstrings** in Google style:
   ```python
   def function_name(param1: str, param2: int) -> bool:
       """
       Brief description of function.
       
       Args:
           param1: Description of param1.
           param2: Description of param2.
           
       Returns:
           Description of return value.
           
       Raises:
           ValueError: When param1 is empty.
       """
   ```

3. **Use constants** from `config.py` instead of magic numbers:
   ```python
   # Good
   margin = DEFAULT_MARGIN
   
   # Bad
   margin = 50  # What does 50 mean?
   ```

4. **Keep functions focused** - one responsibility per function

5. **Use meaningful names**:
   ```python
   # Good
   image_pairs, orphan_files = find_image_pairs(folder)
   
   # Bad
   p, o = find_pairs(f)
   ```

---

## 🏗️ Project Architecture

### Module Organization

```
scan_merger/
├── __init__.py     # Public API exports
├── config.py       # Configuration constants
├── core.py         # Core processing logic
└── gui.py          # GUI implementation
```

### Dependency Flow

```
gui.py ─────► core.py ─────► config.py
   │              │
   │              └──► PIL, numpy (optional)
   │
   └──► customtkinter, tkinterdnd2 (optional)
```

**Key Principle:** `core.py` has no GUI dependencies, enabling:
- Unit testing without GUI
- CLI/script usage
- Multiprocessing support

---

## 🔧 Extending the Application

### Adding a New Background Color

1. Add to `config.py`:
   ```python
   MY_NEW_COLOR = "#123456"
   ```

2. Update the GUI menu in `gui.py`:
   ```python
   self.bg_menu = ctk.CTkOptionMenu(
       ...,
       values=["black", "white", "gray", "Green", "MyColor"],
       ...
   )
   ```

3. Add color resolution in `core.py`:
   ```python
   def _resolve_bg_color(raw_bg_color: str) -> str:
       colors = {
           "Green": GREEN_COLOR,
           "MyColor": MY_NEW_COLOR,
       }
       return colors.get(raw_bg_color, raw_bg_color)
   ```

### Adding a New Layout Mode

1. Add layout calculation function in `core.py`:
   ```python
   def _calculate_diagonal_layout(
       img1: Image.Image,
       img2: Image.Image,
       margin: int
   ) -> Tuple[Tuple[int, int], Tuple[int, int], Tuple[int, int]]:
       # Your layout logic
       return canvas_size, img1_pos, img2_pos
   ```

2. Update `process_single_pair()`:
   ```python
   layout_functions = {
       'Vertical': _calculate_vertical_layout,
       'Horizontal': _calculate_horizontal_layout,
       'Diagonal': _calculate_diagonal_layout,
   }
   
   calc_func = layout_functions[config['layout']]
   canvas_size, img1_pos, img2_pos = calc_func(img1, img2, margin)
   ```

3. Add GUI option in `gui.py`

### Adding New Output Format

1. Add format constant to `config.py`:
   ```python
   PNG_COMPRESSION = 6  # 0-9
   ```

2. Modify save logic in `core.py`:
   ```python
   # Save as PNG
   png_path = output_full_dir / f"combined_{num}.png"
   merged.save(png_path, 'PNG', compress_level=PNG_COMPRESSION)
   ```

---

## 🐛 Debugging

### Enable Verbose Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Common Issues

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: customtkinter` | `pip install customtkinter` |
| Drag & drop not working | Install `tkinterdnd2` |
| Texture generation slow | Install `numpy` |
| EXIF orientation wrong | Check `fix_image_orientation()` |
| Multiprocessing freeze | Call `multiprocessing.freeze_support()` |

### Debug Mode

Add to `gui.py` for verbose output:

```python
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

---

## 📦 Building Executables

### Windows Build

```bash
# Using the batch script
build_exe.bat

# Or manually
pyinstaller --noconfirm --onedir --windowed ^
    --name "ScanMerger" ^
    --collect-all customtkinter ^
    --collect-all tkinterdnd2 ^
    run.py
```

### Build Output

```
dist/
└── ScanMerger/
    ├── ScanMerger.exe    # Main executable
    ├── _internal/        # Dependencies
    └── ...
```

### Distribution

1. Zip the entire `dist/ScanMerger` folder
2. Users can run `ScanMerger.exe` directly
3. No Python installation required

---

## 🤝 Contributing

### Contribution Process

1. **Fork** the repository
2. **Create** a feature branch:
   ```bash
   git checkout -b feature/my-new-feature
   ```
3. **Make** your changes
4. **Test** thoroughly:
   ```bash
   pytest tests/ -v
   ```
5. **Commit** with clear message:
   ```bash
   git commit -m "Add: New texture pattern support"
   ```
6. **Push** to your fork:
   ```bash
   git push origin feature/my-new-feature
   ```
7. **Open** a Pull Request

### Pull Request Guidelines

- [ ] Code passes all tests
- [ ] New features include tests
- [ ] Code follows style guidelines
- [ ] Documentation updated if needed
- [ ] Commit messages are clear

### Commit Message Format

```
<type>: <subject>

<body (optional)>

Types:
- Add: New feature
- Fix: Bug fix
- Docs: Documentation only
- Style: Formatting, no code change
- Refactor: Code restructuring
- Test: Adding tests
- Chore: Maintenance
```

---

## 📋 Release Checklist

1. [ ] Update version in `scan_merger/__init__.py`
2. [ ] Update version in `scan_merger/config.py`
3. [ ] Update `CHANGELOG.md`
4. [ ] Run full test suite
5. [ ] Build executable
6. [ ] Test executable on clean system
7. [ ] Create Git tag
8. [ ] Create GitHub release

---

## 📚 Resources

- [Pillow Documentation](https://pillow.readthedocs.io/)
- [CustomTkinter Documentation](https://customtkinter.tomschimansky.com/)
- [PyInstaller Documentation](https://pyinstaller.org/)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [pytest Documentation](https://docs.pytest.org/)

---

## ❓ Getting Help

- **Issues:** Open a GitHub issue for bugs or feature requests
- **Discussions:** Use GitHub Discussions for questions
- **Code Review:** Tag maintainers in pull requests

Thank you for contributing to Scan Image Merger! 🎉
