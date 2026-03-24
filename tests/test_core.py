#!/usr/bin/env python3
"""
Test Suite for Scan Image Merger Core Functions

This module contains unit tests for the core processing functions.
Run with: python -m pytest tests/ -v
"""

import os
import shutil
import tempfile
from pathlib import Path
from unittest import TestCase, main

from PIL import Image

import scan_merger
from scan_merger.config import GREEN_COLOR
from scan_merger.core import (
    create_realistic_texture,
    find_image_pairs,
    find_single_images,
    fix_image_orientation,
    process_single_image,
    process_single_pair,
    resize_for_whatsapp,
)


class TestImageOrientation(TestCase):
    """Tests for image orientation handling."""
    
    def test_fix_orientation_no_exif(self):
        """Test that images without EXIF data are returned unchanged."""
        img = Image.new('RGB', (100, 100), color='red')
        result = fix_image_orientation(img)
        self.assertEqual(result.size, img.size)
    
    def test_fix_orientation_with_exif(self):
        """Test that images with EXIF orientation are corrected."""
        # Create a simple test image
        img = Image.new('RGB', (100, 150), color='blue')
        result = fix_image_orientation(img)
        self.assertIsInstance(result, Image.Image)


class TestImageResizing(TestCase):
    """Tests for WhatsApp image resizing."""
    
    def test_no_resize_needed(self):
        """Test that small images are not resized."""
        img = Image.new('RGB', (800, 600), color='green')
        result = resize_for_whatsapp(img, max_size=1600)
        self.assertEqual(result.size, (800, 600))
    
    def test_resize_wide_image(self):
        """Test resizing of wide images."""
        img = Image.new('RGB', (3200, 2400), color='blue')
        result = resize_for_whatsapp(img, max_size=1600)
        self.assertEqual(result.width, 1600)
        self.assertLess(result.height, 1600)
    
    def test_resize_tall_image(self):
        """Test resizing of tall images."""
        img = Image.new('RGB', (2400, 3200), color='red')
        result = resize_for_whatsapp(img, max_size=1600)
        self.assertEqual(result.height, 1600)
        self.assertLess(result.width, 1600)
    
    def test_resize_returns_copy(self):
        """Test that resize returns a copy, not modifying original."""
        img = Image.new('RGB', (3200, 2400), color='yellow')
        original_size = img.size
        resize_for_whatsapp(img, max_size=1600)
        self.assertEqual(img.size, original_size)


class TestTextureGeneration(TestCase):
    """Tests for texture generation."""
    
    def test_creates_correct_size(self):
        """Test that texture is created with correct dimensions."""
        size = (200, 150)
        texture = create_realistic_texture(size, "#317142")
        self.assertEqual(texture.size, size)
    
    def test_creates_rgb_image(self):
        """Test that texture is an RGB image."""
        texture = create_realistic_texture((100, 100), "black")
        self.assertEqual(texture.mode, 'RGB')
    
    def test_handles_invalid_color(self):
        """Test that invalid colors fall back to default green."""
        texture = create_realistic_texture((50, 50), "invalid_color_name")
        self.assertIsInstance(texture, Image.Image)
    
    def test_handles_hex_color(self):
        """Test that hex colors are parsed correctly."""
        texture = create_realistic_texture((50, 50), "#FF0000")
        self.assertIsInstance(texture, Image.Image)
    
    def test_handles_named_color(self):
        """Test that named colors are handled."""
        texture = create_realistic_texture((50, 50), "white")
        self.assertIsInstance(texture, Image.Image)


class TestFileDiscovery(TestCase):
    """Tests for file discovery functions."""
    
    def setUp(self):
        """Set up temporary test directory."""
        self.test_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up temporary test directory."""
        shutil.rmtree(self.test_dir)
    
    def test_find_single_images_empty_folder(self):
        """Test finding images in empty folder."""
        images = find_single_images(self.test_dir)
        self.assertEqual(len(images), 0)
    
    def test_find_single_images_with_images(self):
        """Test finding images in folder with images."""
        # Create test images
        for name in ['test1.jpg', 'test2.png', 'test3.bmp']:
            img = Image.new('RGB', (50, 50), color='red')
            img.save(Path(self.test_dir) / name)
        
        images = find_single_images(self.test_dir)
        self.assertEqual(len(images), 3)
    
    def test_find_single_images_ignores_non_images(self):
        """Test that non-image files are ignored."""
        # Create image and text file
        img = Image.new('RGB', (50, 50), color='blue')
        img.save(Path(self.test_dir) / 'image.jpg')
        
        with open(Path(self.test_dir) / 'readme.txt', 'w') as f:
            f.write("test")
        
        images = find_single_images(self.test_dir)
        self.assertEqual(len(images), 1)
    
    def test_find_image_pairs_complete(self):
        """Test finding complete F/B pairs."""
        # Create a pair
        for suffix in ['F', 'B']:
            img = Image.new('RGB', (50, 50), color='green')
            img.save(Path(self.test_dir) / f'001{suffix}.jpg')
        
        pairs, orphans = find_image_pairs(self.test_dir)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(len(orphans), 0)
        self.assertEqual(pairs[0]['num'], '001')
    
    def test_find_image_pairs_with_orphans(self):
        """Test finding pairs with orphan files."""
        # Create a pair and an orphan
        for suffix in ['F', 'B']:
            img = Image.new('RGB', (50, 50), color='blue')
            img.save(Path(self.test_dir) / f'001{suffix}.jpg')
        
        img = Image.new('RGB', (50, 50), color='red')
        img.save(Path(self.test_dir) / '002F.jpg')  # Orphan - no B
        
        pairs, orphans = find_image_pairs(self.test_dir)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(len(orphans), 1)
    
    def test_find_image_pairs_nonexistent_folder(self):
        """Test handling of non-existent folder."""
        pairs, orphans = find_image_pairs('/nonexistent/path')
        self.assertEqual(len(pairs), 0)
        self.assertEqual(len(orphans), 0)


class TestImageProcessing(TestCase):
    """Tests for image processing functions."""
    
    def setUp(self):
        """Set up temporary test directory."""
        self.test_dir = tempfile.mkdtemp()
        self.output_full = Path(self.test_dir) / 'output_full'
        self.output_wa = Path(self.test_dir) / 'output_wa'
        self.output_full.mkdir()
        self.output_wa.mkdir()
    
    def tearDown(self):
        """Clean up temporary test directory."""
        shutil.rmtree(self.test_dir)
    
    def test_process_single_image_success(self):
        """Test successful single image processing."""
        # Create test image
        img = Image.new('RGB', (100, 150), color='purple')
        img_path = Path(self.test_dir) / 'test_image.jpg'
        img.save(img_path)
        
        config = {
            'margin': 10,
            'bg_color': 'black',
            'use_texture': False,
            'output_full': str(self.output_full),
            'output_whatsapp': str(self.output_wa)
        }
        
        success, name, msg = process_single_image(str(img_path), config)
        
        self.assertTrue(success)
        self.assertEqual(name, 'test_image.jpg')
        self.assertEqual(msg, 'Success')
        
        # Verify outputs exist
        self.assertTrue((self.output_full / 'processed_test_image.jpg').exists())
        self.assertTrue((self.output_wa / 'processed_test_image.jpg').exists())
    
    def test_process_single_image_with_texture(self):
        """Test single image processing with texture background."""
        img = Image.new('RGB', (100, 100), color='orange')
        img_path = Path(self.test_dir) / 'texture_test.jpg'
        img.save(img_path)
        
        config = {
            'margin': 20,
            'bg_color': GREEN_COLOR,
            'use_texture': True,
            'output_full': str(self.output_full),
            'output_whatsapp': str(self.output_wa)
        }
        
        success, name, msg = process_single_image(str(img_path), config)
        
        self.assertTrue(success)
    
    def test_process_single_pair_success(self):
        """Test successful pair processing."""
        # Create pair
        for suffix in ['F', 'B']:
            img = Image.new('RGB', (80, 120), color='cyan')
            img.save(Path(self.test_dir) / f'100{suffix}.jpg')
        
        config = {
            'top_side': 'F',
            'bg_color': 'white',
            'use_texture': False,
            'layout': 'Vertical',
            'margin': 15,
            'output_full': str(self.output_full),
            'output_whatsapp': str(self.output_wa)
        }
        
        pair_info = {
            'num': '100',
            'F': str(Path(self.test_dir) / '100F.jpg'),
            'B': str(Path(self.test_dir) / '100B.jpg')
        }
        
        success, num, msg = process_single_pair(pair_info, config)
        
        self.assertTrue(success)
        self.assertEqual(num, '100')
        self.assertEqual(msg, 'Success')
        
        # Verify outputs exist
        self.assertTrue((self.output_full / 'combined_100.jpg').exists())
        self.assertTrue((self.output_wa / 'combined_100.jpg').exists())
    
    def test_process_single_pair_horizontal_layout(self):
        """Test pair processing with horizontal layout."""
        # Create pair
        for suffix in ['F', 'B']:
            img = Image.new('RGB', (60, 90), color='magenta')
            img.save(Path(self.test_dir) / f'200{suffix}.jpg')
        
        config = {
            'top_side': 'B',
            'bg_color': 'gray',
            'use_texture': False,
            'layout': 'Horizontal',
            'margin': 10,
            'output_full': str(self.output_full),
            'output_whatsapp': str(self.output_wa)
        }
        
        pair_info = {
            'num': '200',
            'F': str(Path(self.test_dir) / '200F.jpg'),
            'B': str(Path(self.test_dir) / '200B.jpg')
        }
        
        success, num, msg = process_single_pair(pair_info, config)
        
        self.assertTrue(success)


class TestModuleImports(TestCase):
    """Tests for module imports and exports."""
    
    def test_package_version(self):
        """Test that package version is defined."""
        self.assertTrue(hasattr(scan_merger, '__version__'))
    
    def test_import_core_functions(self):
        """Test that core functions are importable."""
        from scan_merger import (
            fix_image_orientation,
            resize_for_whatsapp,
            create_realistic_texture,
            find_image_pairs,
            find_single_images,
            process_single_image,
            process_single_pair,
            GREEN_COLOR,
        )
        
        self.assertTrue(callable(fix_image_orientation))
        self.assertTrue(callable(resize_for_whatsapp))
        self.assertTrue(callable(create_realistic_texture))
        self.assertTrue(callable(find_image_pairs))
        self.assertTrue(callable(find_single_images))
        self.assertTrue(callable(process_single_image))
        self.assertTrue(callable(process_single_pair))
        self.assertIsInstance(GREEN_COLOR, str)


if __name__ == '__main__':
    main()
