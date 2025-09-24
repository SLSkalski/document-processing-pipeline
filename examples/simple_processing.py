#!/usr/bin/env python3
"""
Simple example of using the document processing pipeline.

This example shows how to process a single PDF document and generate
a visual comparison report.
"""

import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from pipeline import DocumentProcessor


def main():
    """Main example function."""
    
    # Path to a sample PDF (you'll need to provide your own)
    pdf_path = Path("sample_document.pdf")
    
    if not pdf_path.exists():
        print(f"❌ Sample PDF not found: {pdf_path}")
        print("📝 Please place a PDF file named 'sample_document.pdf' in the examples directory")
        return
    
    print(f"🔄 Processing document: {pdf_path}")
    
    try:
        # Initialize the document processor
        processor = DocumentProcessor()
        
        # Process the document
        result = processor.process_document(pdf_path)
        
        # Check results
        if result.success:
            print(f"✅ Successfully processed in {result.processing_time:.2f} seconds")
            print(f"📝 Markdown output: {result.output_file}")
            print(f"🖼️  Images extracted: {len(result.images)}")
            
            if result.comparison_report:
                print(f"📊 Visual comparison report: {result.comparison_report}")
                
                # Ask if user wants to open the report
                response = input("\nOpen visual comparison report in browser? [y/N]: ")
                if response.lower() in ['y', 'yes']:
                    import webbrowser
                    webbrowser.open(f"file://{result.comparison_report}")
            
            # Print sample of extracted content
            if result.markdown_content:
                print("\n📄 Sample of extracted content:")
                print("-" * 50)
                preview = result.markdown_content[:500]
                print(preview + ("..." if len(result.markdown_content) > 500 else ""))
                print("-" * 50)
        else:
            print("❌ Processing failed:")
            for error in result.errors:
                print(f"   • {error}")
        
        # Clean up
        processor.cleanup()
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())