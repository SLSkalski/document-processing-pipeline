# 📄 Document Processing Pipeline

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![GitHub stars](https://img.shields.io/github/stars/SLSkalski/document-processing-pipeline.svg)](https://github.com/SLSkalski/document-processing-pipeline/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/SLSkalski/document-processing-pipeline.svg)](https://github.com/SLSkalski/document-processing-pipeline/issues)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A comprehensive **local** document processing pipeline that converts complex PDFs and images into structured Markdown with advanced OCR, AI-powered image descriptions, and visual inspection tools.

## 🌟 Key Features

- **🔄 Multi-Stage Processing**: Orchestrated pipeline with PDF extraction, OCR, image analysis, and markdown generation
- **🤖 AI-Powered**: Uses SmolVLM4 for automated image descriptions and visual context
- **👁️ Visual Inspection**: Compare original PDFs with processed output to catch conversion errors
- **🔍 Advanced OCR**: RapidOCR3 integration for high-quality text extraction from scanned documents  
- **📊 Comprehensive Reporting**: HTML reports with statistics and quality analysis
- **⚙️ Highly Configurable**: YAML configuration for all processing parameters
- **🚀 100% Local**: No external API calls - everything runs on your machine

## 🛠️ Technology Stack

- **Docling2**: PDF to Markdown conversion with table and image extraction
- **RapidOCR3**: Optical character recognition for scanned documents  
- **SmolVLM4**: Vision-language model for automated image descriptions
- **PyMuPDF**: PDF rendering for visual comparison
- **Rich/Typer**: Beautiful CLI interface with progress tracking

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- Windows/Linux/macOS
- At least 4GB RAM (8GB+ recommended for SmolVLM)
- GPU optional (CUDA-compatible for faster processing)

### Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd document-processing-pipeline
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Install the package**:
   ```bash
   pip install -e .
   ```

## 🚀 Quick Start

### Command Line Usage

#### Process a single document
```bash
process-document process-file document.pdf --open-report
```

#### Process a directory
```bash
process-document process-directory ./documents --output ./output --report
```

#### Process from file list
```bash
process-document process-list file_paths.txt --output ./output
```

#### View configuration
```bash
process-document config-info
```

### Python API Usage

#### Simple Processing
```python
from pipeline import DocumentProcessor

# Initialize processor
processor = DocumentProcessor()

# Process a document
result = processor.process_document("document.pdf")

if result.success:
    print(f"✅ Processed successfully!")
    print(f"📝 Output: {result.output_file}")
    print(f"🖼️ Images: {len(result.images)}")
else:
    print("❌ Processing failed:", result.errors)

# Clean up
processor.cleanup()
```

#### Batch Processing
```python
from pipeline import PipelineManager

# Initialize manager
manager = PipelineManager()

# Process directory
results = manager.process_directory("./documents", "./output")

# Generate report
report_path = manager.generate_batch_report(results)
print(f"📊 Report: {report_path}")

# Get statistics
stats = manager.get_processing_stats(results)
print(f"Success rate: {stats['success_rate']:.1f}%")

manager.cleanup()
```

## ⚙️ Configuration

The pipeline uses YAML configuration files for maximum flexibility. The default `config.yaml` includes:

### Key Configuration Sections

- **General**: Output directories, file size limits, supported formats
- **Docling**: PDF processing, table extraction, image handling
- **RapidOCR**: OCR thresholds, text detection parameters
- **SmolVLM**: Model selection, device configuration, generation settings
- **Visual Inspection**: Comparison reports, thumbnail sizes
- **Pipeline**: Processing stages, error handling, parallel processing

### Sample Configuration
```yaml
general:
  output_dir: "./output"
  temp_dir: "./temp"
  max_file_size_mb: 100
  log_level: "INFO"

docling:
  preserve_images: true
  extract_tables: true
  ocr_enabled: true

rapidocr:
  confidence_threshold: 0.7
  use_angle_cls: true

smolvlm:
  model_name: "HuggingFaceTB/SmolVLM-Instruct"
  device: "auto"
  temperature: 0.3

visual_inspection:
  enabled: true
  auto_open_comparison: false
  export_comparison_html: true

pipeline:
  stages:
    - "pdf_extraction"
    - "ocr_processing" 
    - "image_analysis"
    - "markdown_generation"
    - "visual_inspection"
```

## 🔄 Processing Pipeline

The pipeline consists of five main stages:

### 1. PDF Extraction
- Uses Docling2 to convert PDF to structured Markdown
- Extracts tables, images, and document metadata
- Preserves document structure and formatting

### 2. OCR Processing  
- Applies RapidOCR3 to scanned documents or poor-quality PDFs
- Handles rotated text and multiple languages
- Configurable confidence thresholds

### 3. Image Analysis
- Processes extracted images with SmolVLM4
- Generates contextual descriptions for each image
- Maintains image metadata and positioning

### 4. Markdown Generation
- Combines text content with image descriptions
- Structures output with proper headings and formatting
- Includes metadata headers

### 5. Visual Inspection
- Creates side-by-side comparison reports
- Highlights potential conversion issues
- Generates interactive HTML reports

## 📊 Visual Inspection & Quality Control

The pipeline emphasizes **visual inspection** to catch errors early:

### Comparison Reports
- Side-by-side PDF pages vs processed content
- Image extraction verification  
- Table structure analysis
- Content completeness checking

### Quality Metrics
- Content extraction ratio (chars per page)
- OCR confidence scores
- Image processing success rates
- Common error pattern detection

### HTML Reports
Interactive reports include:
- Document statistics and metrics
- Thumbnail gallery of original pages
- Extracted images with descriptions
- Error analysis and recommendations

## 🎯 Supported Formats

### Input Formats
- **PDF**: Native and scanned documents
- **Images**: PNG, JPG, JPEG, TIFF, BMP
- **Multi-page TIFF**: Document scanning formats

### Output Formats
- **Markdown**: Primary structured output
- **HTML**: Visual comparison reports  
- **JSON**: Processing metadata and results

## 🏗️ Architecture

The pipeline follows a modular architecture:

```
📁 src/
├── 📁 pipeline/          # Main orchestration
├── 📁 processors/        # Individual processing components  
├── 📁 utils/            # Configuration, logging, file handling
├── 📁 visualization/    # Comparison and reporting tools
└── 📁 tests/           # Comprehensive test suite
```

### Key Components

- **DocumentProcessor**: Main pipeline orchestrator
- **PipelineManager**: High-level batch operations
- **DoclingProcessor**: PDF to Markdown conversion
- **OCRProcessor**: Text extraction from images  
- **VLMProcessor**: AI image description generation
- **VisualInspector**: Quality control and comparison

## 🧪 Examples

The `examples/` directory contains:

- **`simple_processing.py`**: Basic single document processing
- **`batch_processing.py`**: Directory processing with reports
- **`custom_config.py`**: Configuration customization examples
- **`api_integration.py`**: Integration with external systems

## 🔧 Advanced Usage

### Custom Processing Stages
```python
# Skip certain stages
processor = DocumentProcessor()
processor.config.pipeline.stages = [
    "pdf_extraction", 
    "visual_inspection"  # Skip OCR and image analysis
]
```

### GPU Acceleration
```yaml
# In config.yaml
smolvlm:
  device: "cuda"  # Use GPU for faster image processing
  
rapidocr:
  det_use_cuda: true  # Enable GPU for OCR
```

### Batch Processing with Custom Reports
```python
manager = PipelineManager()
results = manager.process_directory("./docs")

# Custom report generation
stats = manager.get_processing_stats(results)
html_report = manager.generate_batch_report(results)
json_export = manager.export_results_json(results)
```

## 🐛 Troubleshooting

### Common Issues

#### Low Content Extraction
- **Cause**: Scanned PDF or poor image quality  
- **Solution**: Enable OCR processing, adjust confidence thresholds

#### Missing Images
- **Cause**: Images embedded as vector graphics
- **Solution**: Check Docling configuration, enable image preservation

#### Slow Processing
- **Cause**: Large files or CPU-only processing
- **Solution**: Enable GPU acceleration, reduce file size limits

#### Memory Issues
- **Cause**: Large batch processing or high-resolution images
- **Solution**: Process in smaller batches, reduce image DPI

### Debug Mode
```bash
# Enable detailed logging
process-document process-file document.pdf --config debug_config.yaml
```

```yaml
# debug_config.yaml
logging:
  log_level: "DEBUG"
  detailed_errors: true
  performance_metrics: true
```

## 📈 Performance Optimization

### Hardware Recommendations
- **CPU**: Multi-core processor (8+ cores recommended)
- **RAM**: 8GB minimum, 16GB+ for large batches
- **GPU**: CUDA-compatible for 3-5x speed improvement  
- **Storage**: SSD for faster file I/O

### Configuration Tuning
```yaml
# High-performance configuration
pipeline:
  parallel_processing: true
  chunk_size: 5  # Smaller chunks for memory efficiency

smolvlm:
  device: "cuda"
  batch_size: 4  # Process multiple images simultaneously

rapidocr:
  confidence_threshold: 0.6  # Lower threshold for better recall
```

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup
```bash
# Install development dependencies
pip install -r requirements.txt
pip install -e ".[dev]"

# Run tests
pytest tests/

# Code formatting
black src/ tests/
isort src/ tests/

# Type checking  
mypy src/
```

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Docling**: IBM's excellent PDF processing library
- **RapidOCR**: Fast and accurate OCR engine
- **SmolVLM**: Hugging Face's vision-language model
- **Rich**: Beautiful terminal interfaces
- **PyMuPDF**: PDF rendering and manipulation

## 📞 Support

- 📖 **Documentation**: [Full documentation](docs/)
- 🐛 **Bug Reports**: [GitHub Issues](issues/)
- 💡 **Feature Requests**: [GitHub Discussions](discussions/)
- 📧 **Contact**: [email@example.com](mailto:email@example.com)

---

**Built with ❤️ for document processing enthusiasts**