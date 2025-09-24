"""
Document Processing Pipeline

A comprehensive local document processing pipeline with OCR and visual understanding
capabilities using Docling2, RapidOCR3, and SmolVLM4.
"""

__version__ = "0.1.0"
__author__ = "Document Processing Team"
__email__ = "team@docprocessing.com"

from .pipeline import DocumentProcessor
from .processors import DoclingProcessor, OCRProcessor, VLMProcessor
from .utils import ConfigManager, Logger
from .visualization import VisualInspector

__all__ = [
    "DocumentProcessor",
    "DoclingProcessor", 
    "OCRProcessor",
    "VLMProcessor",
    "ConfigManager",
    "Logger",
    "VisualInspector",
]