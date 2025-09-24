#!/usr/bin/env python3
"""
Simple script to process the NVIDIA PDF using our pipeline components.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def process_nvidia_pdf():
    """Process the NVIDIA PDF and extract information."""
    
    pdf_path = Path("C:/Users/pm21475/Downloads/NVIDIAAn.pdf")
    
    print("🔄 Processing NVIDIA PDF Document")
    print("=" * 60)
    
    if not pdf_path.exists():
        print(f"❌ PDF not found: {pdf_path}")
        return 1
    
    print(f"📄 Input file: {pdf_path}")
    print(f"📊 File size: {pdf_path.stat().st_size / (1024*1024):.1f} MB")
    
    try:
        # Try basic docling processing
        from docling.document_converter import DocumentConverter
        
        print("\n🔄 Initializing Docling converter...")
        converter = DocumentConverter()
        
        print("🔄 Converting PDF to Markdown...")
        result = converter.convert(str(pdf_path))
        
        if result:
            markdown_content = result.document.export_to_markdown()
            
            # Save the output
            output_path = Path("output/NVIDIAAn_processed.md")
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"# NVIDIA Document Analysis\n\n")
                f.write(f"**Source:** {pdf_path}\n")
                f.write(f"**Processed:** {Path(__file__).parent}\n")
                f.write(f"**Content Length:** {len(markdown_content)} characters\n\n")
                f.write("---\n\n")
                f.write(markdown_content)
            
            print(f"✅ Successfully processed PDF!")
            print(f"📝 Output saved to: {output_path}")
            print(f"📊 Content length: {len(markdown_content):,} characters")
            
            # Show first 1000 characters as preview
            print(f"\n📄 Content Preview:")
            print("-" * 60)
            preview = markdown_content[:1000].replace('\n\n\n', '\n\n')
            print(preview)
            if len(markdown_content) > 1000:
                print("\n... [truncated]")
            print("-" * 60)
            
            # Try to extract key information
            print(f"\n🔍 Document Analysis:")
            analyze_content(markdown_content)
            
            return 0
        else:
            print("❌ Failed to convert PDF")
            return 1
            
    except Exception as e:
        print(f"❌ Error processing PDF: {e}")
        
        # Try fallback with basic PDF reading
        try:
            print("\n🔄 Trying fallback PDF reading...")
            import fitz  # PyMuPDF
            
            doc = fitz.open(str(pdf_path))
            text_content = ""
            page_count = doc.page_count
            
            for page_num in range(page_count):
                page = doc[page_num]
                text_content += f"\n--- Page {page_num + 1} ---\n"
                text_content += page.get_text()
            
            doc.close()
            
            # Save fallback output
            output_path = Path("output/NVIDIAAn_fallback.txt")
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"NVIDIA Document - Fallback Text Extraction\n")
                f.write(f"Source: {pdf_path}\n")
                f.write(f"Pages: {page_count}\n")
                f.write("=" * 60 + "\n\n")
                f.write(text_content)
            
            print(f"✅ Fallback text extraction completed!")
            print(f"📝 Output saved to: {output_path}")
            print(f"📊 Pages processed: {page_count}")
            print(f"📊 Content length: {len(text_content):,} characters")
            
            # Show preview
            print(f"\n📄 Content Preview:")
            print("-" * 60)
            preview = text_content[:1500].replace('\n\n\n', '\n\n')
            print(preview)
            if len(text_content) > 1500:
                print("\n... [truncated]")
            print("-" * 60)
            
            # Analyze the content
            print(f"\n🔍 Document Analysis:")
            analyze_content(text_content)
            
            return 0
            
        except Exception as fallback_error:
            print(f"❌ Fallback also failed: {fallback_error}")
            return 1

def analyze_content(content):
    """Analyze the extracted content and provide insights."""
    
    try:
        lines = content.split('\n')
        words = content.split()
        
        print(f"  📊 Lines: {len(lines):,}")
        print(f"  📊 Words: {len(words):,}")
        print(f"  📊 Characters: {len(content):,}")
        
        # Look for key NVIDIA-related terms
        nvidia_terms = [
            'nvidia', 'gpu', 'graphics', 'cuda', 'geforce', 'rtx', 'gtx',
            'artificial intelligence', 'ai', 'machine learning', 'ml',
            'deep learning', 'neural network', 'tensor', 'datacenter',
            'gaming', 'professional', 'workstation', 'automotive',
            'financial', 'revenue', 'earnings', 'quarterly'
        ]
        
        print(f"\n  🔍 Key Topics Found:")
        found_terms = {}
        content_lower = content.lower()
        
        for term in nvidia_terms:
            count = content_lower.count(term.lower())
            if count > 0:
                found_terms[term] = count
        
        # Sort by frequency
        sorted_terms = sorted(found_terms.items(), key=lambda x: x[1], reverse=True)
        
        for term, count in sorted_terms[:10]:  # Top 10 terms
            print(f"    • {term.title()}: {count} mentions")
        
        # Look for sections/headings
        potential_headings = [line.strip() for line in lines if line.strip() and (
            line.strip().isupper() or 
            line.startswith('#') or
            len(line.strip()) < 100 and any(word in line.lower() for word in ['financial', 'revenue', 'quarter', 'results', 'overview', 'highlights'])
        )]
        
        if potential_headings:
            print(f"\n  📋 Potential Document Sections:")
            for heading in potential_headings[:10]:  # First 10 headings
                if heading and len(heading) > 3:
                    print(f"    • {heading[:80]}...")
        
        # Look for numbers that might be financial data
        import re
        financial_numbers = re.findall(r'\$[\d,]+\.?\d*[MmBb]?', content)
        if financial_numbers:
            print(f"\n  💰 Financial Figures Found:")
            unique_numbers = list(set(financial_numbers))[:10]
            for num in unique_numbers:
                print(f"    • {num}")
        
        # Look for dates
        dates = re.findall(r'\b(?:Q[1-4]\s+)?(?:FY\s+)?\d{4}\b|\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b', content)
        if dates:
            print(f"\n  📅 Dates/Periods Mentioned:")
            unique_dates = list(set(dates))[:8]
            for date in unique_dates:
                print(f"    • {date}")
                
    except Exception as e:
        print(f"  ❌ Analysis error: {e}")

if __name__ == "__main__":
    sys.exit(process_nvidia_pdf())