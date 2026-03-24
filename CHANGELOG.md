# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-01-01

### Added
- Initial release of Scan Image Merger
- Modern GUI with CustomTkinter
- Drag and drop folder support (optional tkinterdnd2)
- Thumbnail preview grid
- Two processing modes:
  - **Merge Mode**: Combine F/B image pairs
  - **Single Mode**: Process individual images
- Background options:
  - Solid colors (black, white, gray, green)
  - Realistic canvas/fabric texture
- Layout options:
  - Vertical arrangement
  - Horizontal arrangement
- Dual output:
  - Full quality JPEG (95% quality)
  - WhatsApp-optimized (1600px max, 90% quality)
- Multi-core parallel processing
- EXIF orientation support
- Progress tracking with real-time updates
- Activity log
- Dark mode support
- Windows batch scripts for easy launching and building
- Comprehensive documentation

### Technical
- Modular architecture with separate core and GUI layers
- Type hints throughout codebase
- Unit test coverage
- Configurable constants in config.py
- Optional numpy for faster texture generation

---

## Future Plans

### [1.1.0] - Planned
- Custom color picker for backgrounds
- Batch presets for common workflows
- Watermark support
- PNG output option
- Custom output filename patterns

### [2.0.0] - Planned
- CLI interface for automation
- Configuration file support
- Plugin system for custom processors
- Multi-folder batch processing
- macOS and Linux GUI improvements

---

[1.0.0]: https://github.com/yourusername/scan-image-merger/releases/tag/v1.0.0
