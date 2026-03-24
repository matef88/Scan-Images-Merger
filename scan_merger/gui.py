"""
Modern GUI Application for Scan Image Merger.

This module provides a sleek, user-friendly graphical interface built with
CustomTkinter, featuring drag-and-drop support, thumbnail previews, and
multi-core processing capabilities.
"""

import logging
import os
import threading
import tkinter as tk
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import List, Optional

import customtkinter as ctk
from PIL import Image as PILImage

from scan_merger.config import (
    APP_NAME,
    APP_VERSION,
    DEFAULT_MARGIN,
    LOG_FILENAME,
    MAX_THUMBNAILS_DISPLAYED,
    OUTPUT_FOLDER_FULL,
    OUTPUT_FOLDER_WHATSAPP,
    THUMBNAIL_COLUMNS,
    THUMBNAIL_SIZE,
    WINDOW_SIZE,
)
from scan_merger.core import (
    ImagePair,
    ProcessingConfig,
    SingleImageConfig,
    find_image_pairs,
    find_single_images,
    fix_image_orientation,
    process_single_image,
    process_single_pair,
)

# =============================================================================
# OPTIONAL DEPENDENCIES
# =============================================================================

try:
    from tkinterdnd2 import TkinterDnD, DND_ALL
    HAS_DND: bool = True
except ImportError:
    HAS_DND = False
    logging.warning("tkinterdnd2 not found. Drag and drop will be disabled.")


# =============================================================================
# APPLICATION SETUP
# =============================================================================

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


def setup_logging() -> None:
    """Configure application logging to file."""
    logging.basicConfig(
        filename=LOG_FILENAME,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filemode='w'
    )


# =============================================================================
# DYNAMIC PARENT CLASS
# =============================================================================

def _get_parent_class():
    """Get the appropriate parent class based on DnD availability."""
    if HAS_DND:
        return TkinterDnD.Tk
    return ctk.CTk


# =============================================================================
# MAIN APPLICATION CLASS
# =============================================================================

class ModernMergerApp(ctk.CTk):
    """
    Modern Scan Merger GUI Application.
    
    A feature-rich graphical interface for merging scanned images with:
    - Drag and drop folder selection
    - Real-time thumbnail previews
    - Configurable processing options
    - Multi-core parallel processing
    - Progress tracking and logging
    
    Attributes:
        current_pairs: List of discovered image pairs for merge mode.
        current_singles: List of discovered single images for single mode.
        mode: Current processing mode ('Merge' or 'Single').
    """
    
    def __init__(self):
        """Initialize the application window and all UI components."""
        # Initialize CTk base
        ctk.CTk.__init__(self)
        
        # Initialize DnD if available
        if HAS_DND:
            self.TkdndVersion = TkinterDnD._require(self)
        
        # Window configuration
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry(WINDOW_SIZE)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Register drop target
        if HAS_DND:
            self.drop_target_register(DND_ALL)
            self.dnd_bind('<<Drop>>', self._on_drop)
        
        # State management
        self.current_pairs: List[ImagePair] = []
        self.current_singles: List[str] = []
        self.orphans: List[str] = []
        self.mode = ctk.StringVar(value="Merge")
        
        # Build UI
        self._build_sidebar()
        self._build_main_area()
    
    # =========================================================================
    # UI CONSTRUCTION
    # =========================================================================
    
    def _build_sidebar(self) -> None:
        """Construct the sidebar with configuration options."""
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1)
        
        # Logo/Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="📷 SCAN MERGER",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        # Folder Selection Section
        self._build_folder_section()
        
        # Mode Selection Section
        self._build_mode_section()
        
        # Processing Options Section
        self._build_options_section()
    
    def _build_folder_section(self) -> None:
        """Build folder selection UI components."""
        self.folder_label = ctk.CTkLabel(
            self.sidebar,
            text="📁 Input Folder",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.folder_label.grid(row=1, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.select_folder_btn = ctk.CTkButton(
            self.sidebar,
            text="Select Folder",
            command=self._select_folder
        )
        self.select_folder_btn.grid(row=2, column=0, padx=20, pady=5)
        
        if HAS_DND:
            self.dnd_hint = ctk.CTkLabel(
                self.sidebar,
                text="(or Drag & Drop Folder)",
                font=ctk.CTkFont(size=10, slant="italic"),
                text_color="gray"
            )
            self.dnd_hint.grid(row=3, column=0)
        
        self.folder_path = tk.StringVar(value="")
    
    def _build_mode_section(self) -> None:
        """Build mode selection UI components."""
        # Mode Selection
        self.mode_label = ctk.CTkLabel(
            self.sidebar,
            text="⚙️ Processing Mode",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.mode_label.grid(row=4, column=0, padx=20, pady=(20, 0), sticky="w")
        
        current_row = 5
        
        self.radio_mode_merge = ctk.CTkRadioButton(
            self.sidebar,
            text="Merge Pairs (F/B)",
            variable=self.mode,
            value="Merge",
            command=self._on_mode_change
        )
        self.radio_mode_merge.grid(row=current_row, column=0, padx=20, pady=5, sticky="w")
        current_row += 1
        
        self.radio_mode_single = ctk.CTkRadioButton(
            self.sidebar,
            text="Single Images",
            variable=self.mode,
            value="Single",
            command=self._on_mode_change
        )
        self.radio_mode_single.grid(row=current_row, column=0, padx=20, pady=5, sticky="w")
        current_row += 1
        
        # Separator
        self.sep = ctk.CTkFrame(self.sidebar, height=2, fg_color="gray")
        self.sep.grid(row=current_row, column=0, padx=20, pady=10, sticky="ew")
        current_row += 1
        
        # Merge Options Label
        self.top_side_label = ctk.CTkLabel(
            self.sidebar,
            text="🔄 Merge Options:",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.top_side_label.grid(row=current_row, column=0, padx=20, pady=(0, 0), sticky="w")
        current_row += 1
        
        # Top Side Selection
        self.top_side_var = ctk.StringVar(value="F")
        self.radio_f = ctk.CTkRadioButton(
            self.sidebar,
            text="Front on Top",
            variable=self.top_side_var,
            value="F",
            command=self._refresh_thumbnails
        )
        self.radio_f.grid(row=current_row, column=0, padx=20, pady=5, sticky="w")
        current_row += 1
        
        self.radio_b = ctk.CTkRadioButton(
            self.sidebar,
            text="Back on Top",
            variable=self.top_side_var,
            value="B",
            command=self._refresh_thumbnails
        )
        self.radio_b.grid(row=current_row, column=0, padx=20, pady=5, sticky="w")
        current_row += 1
        
        # Background Options
        self.bg_label = ctk.CTkLabel(
            self.sidebar,
            text="🎨 Background:"
        )
        self.bg_label.grid(row=current_row, column=0, padx=20, pady=(10, 0), sticky="w")
        current_row += 1
        
        self.bg_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.bg_frame.grid(row=current_row, column=0, padx=20, pady=5, sticky="ew")
        current_row += 1
        
        self.bg_color_var = ctk.StringVar(value="black")
        self.bg_menu = ctk.CTkOptionMenu(
            self.bg_frame,
            values=["black", "white", "gray", "Green"],
            variable=self.bg_color_var,
            width=100
        )
        self.bg_menu.pack(side="left", padx=(0, 10))
        
        self.use_texture_var = ctk.BooleanVar(value=False)
        self.texture_check = ctk.CTkCheckBox(
            self.bg_frame,
            text="Texture",
            variable=self.use_texture_var,
            width=60
        )
        self.texture_check.pack(side="left")
        
        # Layout Switch
        self.layout_var = ctk.StringVar(value="Vertical")
        self.layout_switch = ctk.CTkSwitch(
            self.sidebar,
            text="Horizontal Layout",
            command=self._toggle_layout,
            onvalue="Horizontal",
            offvalue="Vertical",
            variable=self.layout_var
        )
        self.layout_switch.grid(row=current_row, column=0, padx=20, pady=10, sticky="w")
        current_row += 1
        
        # Margin Control
        self.margin_frame_top = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.margin_frame_top.grid(row=current_row, column=0, padx=20, pady=(10, 0), sticky="ew")
        current_row += 1
        
        self.margin_label = ctk.CTkLabel(self.margin_frame_top, text="📏 Margin:", anchor="w")
        self.margin_label.pack(side="left")
        
        self.margin_var = tk.IntVar(value=DEFAULT_MARGIN)
        self.margin_entry = ctk.CTkEntry(
            self.margin_frame_top,
            width=50,
            textvariable=self.margin_var
        )
        self.margin_entry.pack(side="right")
        
        self.margin_slider = ctk.CTkSlider(
            self.sidebar,
            from_=0,
            to=200,
            number_of_steps=200,
            variable=self.margin_var
        )
        self.margin_slider.grid(row=current_row, column=0, padx=20, pady=(5, 20), sticky="ew")
    
    def _build_main_area(self) -> None:
        """Build the main content area with preview and controls."""
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_rowconfigure(3, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)
        
        # Header
        self.header = ctk.CTkLabel(
            self.main_frame,
            text="Ready to Merge",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.header.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        # Status
        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text="Select a folder to begin...",
            text_color="gray"
        )
        self.status_label.grid(row=1, column=0, sticky="w", pady=(0, 10))
        
        # Preview Section
        self.preview_label = ctk.CTkLabel(
            self.main_frame,
            text="🖼️ Preview",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.preview_label.grid(row=2, column=0, sticky="w")
        
        self.thumb_scroll = ctk.CTkScrollableFrame(
            self.main_frame,
            height=200,
            orientation="vertical"
        )
        self.thumb_scroll.grid(row=3, column=0, sticky="nsew", pady=(0, 10))
        self.thumb_scroll.grid_remove()  # Hidden initially
        
        # Progress Bar
        self.progress_bar = ctk.CTkProgressBar(self.main_frame)
        self.progress_bar.grid(row=4, column=0, sticky="ew", pady=(0, 15))
        self.progress_bar.set(0)
        
        # Start Button
        self.start_btn = ctk.CTkButton(
            self.main_frame,
            text="🚀 Start Processing",
            command=self._start_processing_thread,
            height=40,
            font=ctk.CTkFont(size=15, weight="bold"),
            state="disabled"
        )
        self.start_btn.grid(row=5, column=0, sticky="ew", pady=10)
        
        # Log Area
        self.log_textbox = ctk.CTkTextbox(self.main_frame, height=80)
        self.log_textbox.grid(row=6, column=0, sticky="nsew")
        self.log_textbox.insert("0.0", "📋 System Log initialized...\n")
    
    # =========================================================================
    # EVENT HANDLERS
    # =========================================================================
    
    def _on_drop(self, event) -> None:
        """Handle drag and drop event."""
        folder = event.data.strip("{}")
        if os.path.isdir(folder):
            self.folder_path.set(folder)
            self._validate_folder(folder)
    
    def _on_mode_change(self) -> None:
        """Handle processing mode change."""
        mode = self.mode.get()
        
        if mode == "Merge":
            self.top_side_label.configure(state="normal")
            self.radio_f.configure(state="normal")
            self.radio_b.configure(state="normal")
            self.layout_switch.configure(state="normal")
        else:
            self.top_side_label.configure(state="disabled")
            self.radio_f.configure(state="disabled")
            self.radio_b.configure(state="disabled")
            self.layout_switch.configure(state="disabled")
        
        if self.folder_path.get():
            self._validate_folder(self.folder_path.get(), reload_files=False)
    
    def _toggle_layout(self) -> None:
        """Handle layout toggle (placeholder for future functionality)."""
        pass
    
    def _select_folder(self) -> None:
        """Open folder selection dialog."""
        from tkinter import filedialog
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path.set(folder)
            self._validate_folder(folder)
    
    # =========================================================================
    # FOLDER VALIDATION & PREVIEW
    # =========================================================================
    
    def _validate_folder(self, folder: str, reload_files: bool = True) -> None:
        """Validate folder and update UI with found items."""
        self._log(f"Scanning folder: {folder} (Mode: {self.mode.get()})")
        
        if reload_files:
            self.current_pairs, self.orphans = find_image_pairs(folder)
            self.current_singles = find_single_images(folder)
        
        mode = self.mode.get()
        
        # Clear previous thumbnails
        for widget in self.thumb_scroll.winfo_children():
            widget.destroy()
        
        if mode == "Merge":
            count = len(self.current_pairs)
            items_to_show = self.current_pairs
            status_text = f"Ready to process {count} pairs. {len(self.orphans)} orphans ignored."
        else:
            count = len(self.current_singles)
            items_to_show = self.current_singles
            status_text = f"Ready to process {count} images."
        
        if count > 0:
            appearance = ctk.get_appearance_mode()
            text_color = "white" if appearance == "Dark" else "black"
            
            self.header.configure(text=f"✅ {count} Items Found", text_color=text_color)
            self.status_label.configure(text=status_text)
            self.start_btn.configure(state="normal", fg_color=("#3B8ED0", "#1F6AA5"))
            
            self.thumb_scroll.grid()
            self._load_thumbnails(items_to_show[:MAX_THUMBNAILS_DISPLAYED])
        else:
            self.header.configure(text="❌ No Items Found", text_color="red")
            self.status_label.configure(text=f"No valid items found for {mode} mode.")
            self.start_btn.configure(state="disabled")
            self.thumb_scroll.grid_remove()
        
        if mode == "Merge" and self.orphans:
            self._log(f"⚠️ Warning: {len(self.orphans)} orphan files found.")
    
    def _refresh_thumbnails(self) -> None:
        """Refresh thumbnail display based on current settings."""
        if not self.folder_path.get():
            return
        
        for widget in self.thumb_scroll.winfo_children():
            widget.destroy()
        
        mode = self.mode.get()
        if mode == "Merge" and self.current_pairs:
            self._load_thumbnails(self.current_pairs[:MAX_THUMBNAILS_DISPLAYED])
        elif mode == "Single" and self.current_singles:
            self._load_thumbnails(self.current_singles[:MAX_THUMBNAILS_DISPLAYED])
    
    def _load_thumbnails(self, items: List) -> None:
        """Load and display thumbnails for the given items."""
        side_key = self.top_side_var.get()
        mode = self.mode.get()
        
        for i, item in enumerate(items):
            try:
                if mode == "Merge":
                    img_path = item[side_key]
                    label_text = f"#{item['num']}"
                else:
                    img_path = item
                    label_text = Path(item).name[:15]
                
                pil_img = PILImage.open(img_path)
                pil_img = fix_image_orientation(pil_img)
                pil_img.thumbnail((THUMBNAIL_SIZE, THUMBNAIL_SIZE))
                
                ctk_img = ctk.CTkImage(
                    light_image=pil_img,
                    dark_image=pil_img,
                    size=pil_img.size
                )
                
                frame = ctk.CTkFrame(self.thumb_scroll, fg_color="transparent")
                row = i // THUMBNAIL_COLUMNS
                col = i % THUMBNAIL_COLUMNS
                frame.grid(row=row, column=col, padx=5, pady=5)
                
                lbl = ctk.CTkLabel(frame, image=ctk_img, text="")
                lbl.pack()
                ctk.CTkLabel(frame, text=label_text, font=("Arial", 10)).pack()
                
            except Exception:
                pass
    
    # =========================================================================
    # PROCESSING
    # =========================================================================
    
    def _start_processing_thread(self) -> None:
        """Start processing in a background thread."""
        folder = self.folder_path.get()
        if not folder:
            return
        
        self.start_btn.configure(state="disabled", text="⏳ Processing...")
        self.progress_bar.set(0)
        
        threading.Thread(
            target=self._run_process,
            args=(folder,),
            daemon=True
        ).start()
    
    def _run_process(self, folder: str) -> None:
        """Execute the processing workflow."""
        setup_logging()
        self._log("-" * 30)
        mode = self.mode.get()
        self._log(f"Starting batch processing (Mode: {mode})...")
        
        # Create output directories
        output_full = Path(folder) / OUTPUT_FOLDER_FULL
        output_whatsapp = Path(folder) / OUTPUT_FOLDER_WHATSAPP
        output_full.mkdir(exist_ok=True)
        output_whatsapp.mkdir(exist_ok=True)
        
        # Build config
        config = {
            'top_side': self.top_side_var.get(),
            'bg_color': self.bg_color_var.get(),
            'use_texture': self.use_texture_var.get(),
            'layout': self.layout_var.get(),
            'margin': self.margin_var.get(),
            'output_full': str(output_full),
            'output_whatsapp': str(output_whatsapp)
        }
        
        # Get items and processing function
        if mode == "Merge":
            pairs, _ = find_image_pairs(folder)
            items = pairs
            process_func = process_single_pair
        else:
            items = find_single_images(folder)
            process_func = process_single_image
        
        total = len(items)
        processed = 0
        success_count = 0
        
        with ProcessPoolExecutor() as executor:
            if mode == "Merge":
                futures = {
                    executor.submit(process_func, item, config): item['num']
                    for item in items
                }
            else:
                futures = {
                    executor.submit(process_func, item, config): Path(item).name
                    for item in items
                }
            
            for future in as_completed(futures):
                item_id = futures[future]
                success, num, msg = future.result()
                processed += 1
                
                progress = processed / total
                self.after(0, lambda: self.progress_bar.set(progress))
                self.after(
                    0,
                    lambda p=processed, t=total: self.status_label.configure(
                        text=f"Processing {p}/{t}..."
                    )
                )
                
                if success:
                    success_count += 1
                    self.after(0, lambda n=num: self._log(f"✓ {n}: Success"))
                else:
                    self.after(0, lambda n=num, m=msg: self._log(f"✗ {n}: Failed - {m}"))
        
        self.after(
            0,
            lambda: self._finish_processing(success_count, total, str(output_full))
        )
    
    def _finish_processing(self, success: int, total: int, output_path: str) -> None:
        """Handle processing completion."""
        self._log("-" * 30)
        self._log(f"✅ Completed: {success}/{total} successful.")
        
        self.header.configure(text="🎉 Processing Complete")
        self.status_label.configure(text=f"Successfully processed {success} of {total} items.")
        self.start_btn.configure(state="normal", text="🚀 Start Processing")
        
        SuccessDialog(self, success, output_path)
    
    # =========================================================================
    # UTILITIES
    # =========================================================================
    
    def _log(self, message: str) -> None:
        """Append message to the log textbox."""
        self.log_textbox.insert("end", message + "\n")
        self.log_textbox.see("end")


# =============================================================================
# SUCCESS DIALOG
# =============================================================================

class SuccessDialog(ctk.CTkToplevel):
    """Dialog displayed upon successful processing completion."""
    
    def __init__(self, parent, count: int, folder_path: str):
        """
        Initialize the success dialog.
        
        Args:
            parent: Parent window.
            count: Number of successfully processed items.
            folder_path: Path to output folder.
        """
        super().__init__(parent)
        self.title("✅ Processing Complete")
        self.geometry("400x200")
        self.resizable(False, False)
        
        self.folder_path = folder_path
        
        # Center on parent
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (width // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Message frame
        self.msg_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.msg_frame.grid(row=0, column=0, padx=20, pady=20)
        
        ctk.CTkLabel(
            self.msg_frame,
            text="🎉 Processing Complete!",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(0, 10))
        
        ctk.CTkLabel(
            self.msg_frame,
            text=f"Successfully processed {count} items."
        ).pack()
        
        # Button frame
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.grid(row=1, column=0, padx=20, pady=(0, 20))
        
        ctk.CTkButton(
            self.btn_frame,
            text="📁 Open Output Folder",
            command=self._open_folder
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            self.btn_frame,
            text="Close",
            command=self.destroy,
            fg_color="gray",
            hover_color="darkgray"
        ).pack(side="right", padx=10)
        
        self.grab_set()
        self.focus_set()
    
    def _open_folder(self) -> None:
        """Open the output folder in file explorer."""
        try:
            os.startfile(self.folder_path)
        except Exception:
            pass
        self.destroy()


# =============================================================================
# APPLICATION ENTRY POINT
# =============================================================================

def main():
    """Application entry point."""
    import multiprocessing
    multiprocessing.freeze_support()
    
    app = ModernMergerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
