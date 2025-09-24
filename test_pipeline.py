#!/usr/bin/env python3
"""
Basic test script to validate the document processing pipeline.

This script tests the core functionality without requiring actual documents.
"""

import sys
from pathlib import Path
import tempfile
from PIL import Image
import io
import base64

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_configuration():
    """Test configuration loading."""
    print("🧪 Testing configuration loading...")
    
    try:
        from utils import ConfigManager
        
        # Test default configuration
        config_manager = ConfigManager()
        config = config_manager.config
        
        # Validate key settings exist
        assert hasattr(config, 'general')
        assert hasattr(config, 'docling')
        assert hasattr(config, 'rapidocr')
        assert hasattr(config, 'smolvlm')
        assert hasattr(config, 'pipeline')
        
        print("  ✅ Configuration loaded successfully")
        print(f"  📁 Output directory: {config.general.output_dir}")
        print(f"  ⚙️  Pipeline stages: {len(config.pipeline.stages)}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Configuration test failed: {e}")
        return False


def test_logger():
    """Test logging functionality."""
    print("🧪 Testing logger functionality...")
    
    try:
        from utils import Logger
        
        # Create logger
        logger = Logger.get_logger("Test")
        
        # Test basic logging
        logger.info("Test info message")
        logger.success("Test success message")
        logger.warning("Test warning message")
        
        # Test timer functionality
        logger.start_timer("test_operation")
        logger.end_timer("test_operation")
        
        print("  ✅ Logger functioning correctly")
        return True
        
    except Exception as e:
        print(f"  ❌ Logger test failed: {e}")
        return False


def test_image_utils():
    """Test image utility functions."""
    print("🧪 Testing image utilities...")
    
    try:
        from utils import ImageUtils
        
        # Create a test image
        test_image = Image.new('RGB', (100, 100), color='red')
        
        # Test thumbnail creation
        thumbnail = ImageUtils.create_thumbnail(test_image, (50, 50))
        assert thumbnail.size[0] <= 50
        assert thumbnail.size[1] <= 50
        
        # Test base64 conversion
        base64_str = ImageUtils.image_to_base64(test_image)
        assert isinstance(base64_str, str)
        assert len(base64_str) > 0
        
        # Test base64 back to image
        restored_image = ImageUtils.base64_to_image(base64_str)
        assert restored_image.size == test_image.size
        
        # Test image stats
        stats = ImageUtils.get_image_stats(test_image)
        assert 'width' in stats
        assert 'height' in stats
        assert stats['width'] == 100
        assert stats['height'] == 100
        
        print("  ✅ Image utilities working correctly")
        return True
        
    except Exception as e:
        print(f"  ❌ Image utilities test failed: {e}")
        return False


def test_file_utils():
    """Test file utility functions."""
    print("🧪 Testing file utilities...")
    
    try:
        from utils import FileUtils
        
        # Test format checking
        assert FileUtils.is_supported_format("test.pdf", "pdf")
        assert FileUtils.is_supported_format("test.png", "image")
        assert not FileUtils.is_supported_format("test.txt", "pdf")
        
        # Test filename cleaning
        cleaned = FileUtils.clean_filename("invalid<>name.pdf")
        assert "<" not in cleaned
        assert ">" not in cleaned
        
        print("  ✅ File utilities working correctly")
        return True
        
    except Exception as e:
        print(f"  ❌ File utilities test failed: {e}")
        return False


def test_processor_initialization():
    """Test processor initialization without processing."""
    print("🧪 Testing processor initialization...")
    
    try:
        from processors import BaseProcessor, ProcessingResult
        
        # Test processing result
        result = ProcessingResult()
        result.add_error("Test error")
        result.add_warning("Test warning")
        result.update_metadata(test_key="test_value")
        
        assert not result.success
        assert len(result.errors) == 1
        assert len(result.warnings) == 1
        assert result.metadata["test_key"] == "test_value"
        
        print("  ✅ Processors can be initialized")
        return True
        
    except Exception as e:
        print(f"  ❌ Processor test failed: {e}")
        return False


def test_visual_inspector():
    """Test visual inspector without PDF."""
    print("🧪 Testing visual inspector...")
    
    try:
        from visualization import VisualInspector
        
        # Initialize inspector
        inspector = VisualInspector()
        
        # Test markdown analysis
        test_markdown = """
# Test Document

This is a test document with:
- A list item
- Another item

## Section 2

Some content here.

| Column 1 | Column 2 |
|----------|----------|
| Data 1   | Data 2   |
        """
        
        structure = inspector._analyze_markdown_structure(test_markdown)
        
        assert structure['total_lines'] > 0
        assert len(structure['headings']) >= 2
        assert structure['tables'] >= 1
        assert structure['lists'] >= 1
        
        print("  ✅ Visual inspector functioning correctly")
        return True
        
    except Exception as e:
        print(f"  ❌ Visual inspector test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("🚀 Starting Document Processing Pipeline Tests")
    print("=" * 60)
    
    tests = [
        test_configuration,
        test_logger,
        test_image_utils,
        test_file_utils,
        test_processor_initialization,
        test_visual_inspector,
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test {test_func.__name__} crashed: {e}")
            failed += 1
        print()
    
    print("=" * 60)
    print(f"📊 Test Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All tests passed! The pipeline is ready to use.")
        print("\n💡 Next steps:")
        print("1. Place a PDF file in the examples directory")
        print("2. Run: python examples/simple_processing.py")
        print("3. Or use the CLI: python -m src.pipeline.cli process-file your_file.pdf")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the error messages above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())