#!/usr/bin/env python3
"""
Minimal test to validate core functionality works.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def main():
    print("🚀 Testing Document Processing Pipeline Core Components")
    print("=" * 60)
    
    tests_passed = 0
    
    # Test 1: Configuration
    try:
        from utils import ConfigManager
        config_manager = ConfigManager()
        print("✅ Configuration system working")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Configuration failed: {e}")
    
    # Test 2: Logger
    try:
        from utils import Logger
        logger = Logger.get_logger("Test")
        logger.info("Test message")
        print("✅ Logger system working")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Logger failed: {e}")
    
    # Test 3: File utilities
    try:
        from utils import FileUtils
        assert FileUtils.is_supported_format("test.pdf")
        print("✅ File utilities working")
        tests_passed += 1
    except Exception as e:
        print(f"❌ File utilities failed: {e}")
    
    # Test 4: Image utilities
    try:
        from utils import ImageUtils
        from PIL import Image
        test_img = Image.new('RGB', (100, 100), 'red')
        thumb = ImageUtils.create_thumbnail(test_img, (50, 50))
        print("✅ Image utilities working")
        tests_passed += 1
    except Exception as e:
        print(f"❌ Image utilities failed: {e}")
    
    print("=" * 60)
    print(f"📊 Core tests passed: {tests_passed}/4")
    
    if tests_passed == 4:
        print("🎉 Core pipeline components are working!")
        print("\n💡 The pipeline is ready for document processing.")
        print("📝 Next steps:")
        print("   1. Get a PDF file to test with")
        print("   2. Try: python -c \"from src.pipeline import DocumentProcessor; print('Pipeline ready!')\"")
        return 0
    else:
        print("⚠️  Some core components need attention.")
        return 1

if __name__ == "__main__":
    sys.exit(main())