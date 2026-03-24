"""
Configuration settings and constants for the Scan Image Merger application.
"""

# =============================================================================
# COLOR CONSTANTS
# =============================================================================

GREEN_COLOR: str = "#317142"
"""Standard green color for stamps and backgrounds (RGB hex)."""

# =============================================================================
# APPLICATION SETTINGS
# =============================================================================

APP_NAME: str = "Scan Image Merger"
"""Application display name."""

APP_VERSION: str = "1.0.0"
"""Current application version."""

WINDOW_SIZE: str = "900x700"
"""Default window dimensions."""

LOG_FILENAME: str = "processing_log.txt"
"""Log file name for processing operations."""

# =============================================================================
# IMAGE PROCESSING DEFAULTS
# =============================================================================

DEFAULT_MARGIN: int = 50
"""Default margin size in pixels."""

MAX_WHATSAPP_SIZE: int = 1600
"""Maximum dimension for WhatsApp-optimized images."""

FULL_QUALITY_JPEG: int = 95
"""JPEG quality for full-resolution output (1-100)."""

WHATSAPP_QUALITY_JPEG: int = 90
"""JPEG quality for WhatsApp-optimized output (1-100)."""

# =============================================================================
# SUPPORTED FILE EXTENSIONS
# =============================================================================

SUPPORTED_IMAGE_EXTENSIONS: frozenset = frozenset({
    '.jpg', '.jpeg', '.png', '.tiff', '.tif', '.bmp'
})
"""Set of supported image file extensions."""

# =============================================================================
# OUTPUT FOLDER NAMES
# =============================================================================

OUTPUT_FOLDER_FULL: str = "combined_full"
"""Output folder name for full-quality images."""

OUTPUT_FOLDER_WHATSAPP: str = "combined_whatsapp"
"""Output folder name for WhatsApp-optimized images."""

# =============================================================================
# THUMBNAIL SETTINGS
# =============================================================================

THUMBNAIL_SIZE: int = 100
"""Maximum dimension for thumbnail previews."""

THUMBNAIL_COLUMNS: int = 4
"""Number of columns in thumbnail grid."""

MAX_THUMBNAILS_DISPLAYED: int = 50
"""Maximum number of thumbnails to display at once."""
