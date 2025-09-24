"""Visual inspector for comparing original documents with processed output."""

import json
import webbrowser
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from datetime import datetime
import base64
import io

from PIL import Image
import fitz  # PyMuPDF for PDF rendering

from ..utils import ImageUtils, FileUtils


class VisualInspector:
    """Tool for visually inspecting document processing results."""
    
    def __init__(self, config: Dict[str, Any] = None, logger=None):
        """
        Initialize visual inspector.
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        self.config = config or {}
        self.logger = logger
        self.comparison_data = []
    
    def compare_pdf_to_markdown(self, pdf_path: Union[str, Path], 
                               markdown_content: str,
                               images: List[Dict[str, Any]] = None,
                               metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Compare original PDF with markdown conversion results.
        
        Args:
            pdf_path: Path to original PDF
            markdown_content: Converted markdown content
            images: List of extracted images
            metadata: Processing metadata
            
        Returns:
            Comparison result dictionary
        """
        try:
            self.log_info(f"Creating visual comparison for: {Path(pdf_path).name}")
            
            # Extract PDF pages as images
            pdf_images = self._extract_pdf_pages(pdf_path)
            
            # Parse markdown structure
            markdown_structure = self._analyze_markdown_structure(markdown_content)
            
            # Create comparison data
            comparison_result = {
                'source_file': str(pdf_path),
                'timestamp': datetime.now().isoformat(),
                'pdf_pages': len(pdf_images),
                'markdown_structure': markdown_structure,
                'images': images or [],
                'metadata': metadata or {},
                'pdf_thumbnails': self._create_pdf_thumbnails(pdf_images),
                'comparison_issues': []
            }
            
            # Perform analysis
            issues = self._analyze_conversion_quality(pdf_images, markdown_content, images)
            comparison_result['comparison_issues'] = issues
            
            # Store for later use
            self.comparison_data.append(comparison_result)
            
            self.log_success(f"Visual comparison created for: {Path(pdf_path).name}")
            return comparison_result
            
        except Exception as e:
            self.log_error(f"Error creating visual comparison: {e}")
            return {}
    
    def create_html_report(self, comparison_result: Dict[str, Any], 
                          output_path: Optional[Union[str, Path]] = None) -> Path:
        """
        Create an HTML report for visual inspection.
        
        Args:
            comparison_result: Result from compare_pdf_to_markdown
            output_path: Output path for HTML file
            
        Returns:
            Path to created HTML file
        """
        try:
            # Generate output path if not provided
            if output_path is None:
                source_name = Path(comparison_result['source_file']).stem
                output_path = Path(self.config.get('output_dir', './output')) / f"{source_name}_comparison.html"
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Generate HTML content
            html_content = self._generate_html_report(comparison_result)
            
            # Write HTML file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.log_success(f"HTML comparison report created: {output_path}")
            return output_path
            
        except Exception as e:
            self.log_error(f"Error creating HTML report: {e}")
            return Path()
    
    def open_comparison(self, html_path: Union[str, Path]):
        """
        Open comparison report in default web browser.
        
        Args:
            html_path: Path to HTML comparison file
        """
        try:
            html_path = Path(html_path)
            if html_path.exists():
                webbrowser.open(f"file://{html_path.absolute()}")
                self.log_info(f"Opened comparison in browser: {html_path}")
            else:
                self.log_error(f"HTML file not found: {html_path}")
        except Exception as e:
            self.log_error(f"Error opening comparison: {e}")
    
    def _extract_pdf_pages(self, pdf_path: Union[str, Path]) -> List[Image.Image]:
        """Extract PDF pages as PIL Images."""
        try:
            pdf_document = fitz.open(str(pdf_path))
            pages = []
            
            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]
                
                # Render page to image
                mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better quality
                pix = page.get_pixmap(matrix=mat)
                
                # Convert to PIL Image
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))
                pages.append(img)
            
            pdf_document.close()
            return pages
            
        except Exception as e:
            self.log_error(f"Error extracting PDF pages: {e}")
            return []
    
    def _create_pdf_thumbnails(self, pdf_images: List[Image.Image]) -> List[str]:
        """Create base64-encoded thumbnails of PDF pages."""
        thumbnails = []
        
        try:
            thumbnail_size = tuple(self.config.get('thumbnail_size', [300, 400]))
            
            for img in pdf_images:
                # Create thumbnail
                thumbnail = ImageUtils.create_thumbnail(img, thumbnail_size)
                
                # Convert to base64
                base64_str = ImageUtils.image_to_base64(thumbnail, format='PNG')
                thumbnails.append(base64_str)
                
        except Exception as e:
            self.log_error(f"Error creating thumbnails: {e}")
        
        return thumbnails
    
    def _analyze_markdown_structure(self, markdown_content: str) -> Dict[str, Any]:
        """Analyze the structure of markdown content."""
        try:
            lines = markdown_content.split('\n')
            structure = {
                'total_lines': len(lines),
                'headings': [],
                'tables': 0,
                'images': 0,
                'lists': 0,
                'code_blocks': 0,
                'word_count': len(markdown_content.split())
            }
            
            in_code_block = False
            
            for i, line in enumerate(lines):
                stripped = line.strip()
                
                # Code blocks
                if stripped.startswith('```'):
                    in_code_block = not in_code_block
                    if not in_code_block:
                        structure['code_blocks'] += 1
                    continue
                
                if in_code_block:
                    continue
                
                # Headings
                if stripped.startswith('#'):
                    level = len(stripped.split()[0])
                    heading_text = stripped[level:].strip()
                    structure['headings'].append({
                        'level': level,
                        'text': heading_text,
                        'line': i + 1
                    })
                
                # Tables
                elif '|' in stripped and len(stripped.split('|')) > 2:
                    # Simple table detection
                    if i == 0 or not lines[i-1].strip().count('|'):
                        structure['tables'] += 1
                
                # Images
                elif stripped.startswith('!['):
                    structure['images'] += 1
                
                # Lists
                elif stripped.startswith(('- ', '* ', '+ ')) or (stripped and stripped[0].isdigit() and '. ' in stripped):
                    # Only count the start of lists
                    if i == 0 or not lines[i-1].strip().startswith(('- ', '* ', '+ ')):
                        structure['lists'] += 1
            
            return structure
            
        except Exception as e:
            self.log_error(f"Error analyzing markdown structure: {e}")
            return {}
    
    def _analyze_conversion_quality(self, pdf_images: List[Image.Image], 
                                  markdown_content: str,
                                  extracted_images: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Analyze potential issues with the conversion."""
        issues = []
        
        try:
            # Check if number of pages matches content length
            content_ratio = len(markdown_content) / len(pdf_images) if pdf_images else 0
            if content_ratio < 100:  # Less than 100 chars per page might indicate poor extraction
                issues.append({
                    'type': 'warning',
                    'category': 'content_extraction',
                    'message': f'Low content ratio: {content_ratio:.1f} chars/page. Content may be poorly extracted.'
                })
            
            # Check for missing images
            if extracted_images is None or len(extracted_images) == 0:
                issues.append({
                    'type': 'info',
                    'category': 'image_extraction',
                    'message': 'No images were extracted from the document.'
                })
            
            # Check markdown structure
            if '# ' not in markdown_content:
                issues.append({
                    'type': 'warning',
                    'category': 'structure',
                    'message': 'No headings found in markdown. Document structure may not be preserved.'
                })
            
            # Check for potential OCR issues
            ocr_indicators = ['�', '|||', '   ', '\n\n\n\n']
            for indicator in ocr_indicators:
                if indicator in markdown_content:
                    issues.append({
                        'type': 'warning',
                        'category': 'ocr_quality',
                        'message': f'Potential OCR artifacts detected: "{indicator}"'
                    })
                    break
            
            # Check content length
            if len(markdown_content.strip()) == 0:
                issues.append({
                    'type': 'error',
                    'category': 'content_extraction',
                    'message': 'No content was extracted from the document.'
                })
            elif len(markdown_content.strip()) < 50:
                issues.append({
                    'type': 'warning',
                    'category': 'content_extraction',
                    'message': 'Very little content was extracted. Check if document contains scanned images.'
                })
                
        except Exception as e:
            self.log_error(f"Error analyzing conversion quality: {e}")
            issues.append({
                'type': 'error',
                'category': 'analysis',
                'message': f'Error during quality analysis: {str(e)}'
            })
        
        return issues
    
    def _generate_html_report(self, comparison_result: Dict[str, Any]) -> str:
        """Generate HTML report content."""
        try:
            source_file = Path(comparison_result['source_file']).name
            timestamp = comparison_result['timestamp']
            
            # Build HTML content
            html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document Processing Comparison - {source_file}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 30px;
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #007acc;
            padding-bottom: 10px;
        }}
        .meta-info {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            border-left: 4px solid #007acc;
        }}
        .section {{
            margin: 30px 0;
        }}
        .section h2 {{
            color: #444;
            margin-bottom: 15px;
        }}
        .pdf-pages {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .pdf-page {{
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 10px;
            background: white;
        }}
        .pdf-page img {{
            width: 100%;
            height: auto;
            border: 1px solid #eee;
        }}
        .markdown-preview {{
            background: #f8f8f8;
            padding: 20px;
            border-radius: 5px;
            border: 1px solid #ddd;
            white-space: pre-wrap;
            font-family: monospace;
            max-height: 500px;
            overflow-y: auto;
        }}
        .issues {{
            margin: 20px 0;
        }}
        .issue {{
            padding: 10px 15px;
            margin: 5px 0;
            border-radius: 5px;
            border-left: 4px solid;
        }}
        .issue.error {{
            background: #fff5f5;
            border-left-color: #e53e3e;
            color: #721c24;
        }}
        .issue.warning {{
            background: #fffbeb;
            border-left-color: #d69e2e;
            color: #744210;
        }}
        .issue.info {{
            background: #ebf8ff;
            border-left-color: #3182ce;
            color: #2a4365;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }}
        .stat-card {{
            background: #f7fafc;
            padding: 15px;
            border-radius: 5px;
            border: 1px solid #e2e8f0;
        }}
        .stat-value {{
            font-size: 24px;
            font-weight: bold;
            color: #2d3748;
        }}
        .stat-label {{
            color: #4a5568;
            font-size: 14px;
        }}
        .images-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }}
        .image-card {{
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 10px;
            background: white;
        }}
        .image-card img {{
            width: 100%;
            height: auto;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📄 Document Processing Comparison Report</h1>
        
        <div class="meta-info">
            <strong>Source File:</strong> {source_file}<br>
            <strong>Processed At:</strong> {timestamp}<br>
            <strong>Pages:</strong> {comparison_result.get('pdf_pages', 'Unknown')}
        </div>
"""
            
            # Add issues section
            issues = comparison_result.get('comparison_issues', [])
            if issues:
                html += """
        <div class="section">
            <h2>🔍 Analysis Issues</h2>
            <div class="issues">
"""
                for issue in issues:
                    html += f"""
                <div class="issue {issue['type']}">
                    <strong>[{issue['category'].upper()}]</strong> {issue['message']}
                </div>
"""
                html += """
            </div>
        </div>
"""
            
            # Add statistics
            structure = comparison_result.get('markdown_structure', {})
            html += f"""
        <div class="section">
            <h2>📊 Document Statistics</h2>
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-value">{structure.get('word_count', 0)}</div>
                    <div class="stat-label">Words Extracted</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{len(structure.get('headings', []))}</div>
                    <div class="stat-label">Headings Found</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{structure.get('tables', 0)}</div>
                    <div class="stat-label">Tables Detected</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{len(comparison_result.get('images', []))}</div>
                    <div class="stat-label">Images Extracted</div>
                </div>
            </div>
        </div>
"""
            
            # Add PDF pages section
            thumbnails = comparison_result.get('pdf_thumbnails', [])
            if thumbnails:
                html += """
        <div class="section">
            <h2>📑 Original PDF Pages</h2>
            <div class="pdf-pages">
"""
                for i, thumbnail in enumerate(thumbnails):
                    html += f"""
                <div class="pdf-page">
                    <h4>Page {i+1}</h4>
                    <img src="data:image/png;base64,{thumbnail}" alt="PDF Page {i+1}">
                </div>
"""
                html += """
            </div>
        </div>
"""
            
            # Add extracted images section
            extracted_images = comparison_result.get('images', [])
            if extracted_images:
                html += """
        <div class="section">
            <h2>🖼️ Extracted Images</h2>
            <div class="images-grid">
"""
                for i, img_data in enumerate(extracted_images):
                    caption = img_data.get('caption', 'No caption')
                    description = img_data.get('description', 'No description available')
                    
                    html += f"""
                <div class="image-card">
                    <h4>Image {i+1}</h4>
"""
                    if 'base64' in img_data:
                        html += f'<img src="data:image/png;base64,{img_data["base64"]}" alt="Extracted Image {i+1}">'
                    
                    html += f"""
                    <p><strong>Caption:</strong> {caption}</p>
                    <p><strong>Description:</strong> {description}</p>
                </div>
"""
                html += """
            </div>
        </div>
"""
            
            html += """
        <div class="section">
            <h2>🔗 Processing Details</h2>
            <p>This report was generated by the Document Processing Pipeline to help you visually inspect the conversion results.</p>
            <p><strong>Tip:</strong> Compare the original PDF pages above with the extracted content to identify any missing or incorrectly processed elements.</p>
        </div>
    </div>
</body>
</html>
"""
            
            return html
            
        except Exception as e:
            self.log_error(f"Error generating HTML content: {e}")
            return f"<html><body><h1>Error generating report: {e}</h1></body></html>"
    
    def export_comparison_data(self, output_path: Union[str, Path]) -> Path:
        """
        Export comparison data to JSON file.
        
        Args:
            output_path: Path to output JSON file
            
        Returns:
            Path to exported file
        """
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            export_data = {
                'export_timestamp': datetime.now().isoformat(),
                'comparisons': self.comparison_data,
                'config': self.config
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.log_success(f"Comparison data exported: {output_path}")
            return output_path
            
        except Exception as e:
            self.log_error(f"Error exporting comparison data: {e}")
            return Path()
    
    def log_info(self, message: str):
        """Log info message."""
        if self.logger:
            self.logger.info(message)
    
    def log_success(self, message: str):
        """Log success message."""
        if self.logger:
            self.logger.success(message)
    
    def log_warning(self, message: str):
        """Log warning message."""
        if self.logger:
            self.logger.warning(message)
    
    def log_error(self, message: str):
        """Log error message."""
        if self.logger:
            self.logger.error(message)