"""Docling processor for PDF to Markdown conversion."""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from docling.document_converter import DocumentConverter

from .base_processor import BaseProcessor, ProcessingResult
from ..utils import ImageUtils


class DoclingProcessor(BaseProcessor):
    """Processor for converting documents using Docling2."""
    
    def __init__(self, config: Dict[str, Any] = None, logger=None):
        """
        Initialize Docling processor.
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        super().__init__(config, logger)
        self.converter = None
        self.pdf_options = None
    
    def initialize(self) -> bool:
        """
        Initialize the Docling converter.
        
        Returns:
            True if initialization successful
        """
        try:
            self.log_info("Initializing Docling processor...")
            
            # Initialize converter
            self.converter = DocumentConverter()
            
            self._initialized = True
            self.log_success("Docling processor initialized successfully")
            return True
            
        except Exception as e:
            self.log_error(f"Failed to initialize Docling processor: {e}")
            return False
    
    def process(self, input_path: Union[str, Path], **kwargs) -> ProcessingResult:
        """
        Process a document using Docling.
        
        Args:
            input_path: Path to input document
            **kwargs: Additional processing parameters
            
        Returns:
            ProcessingResult object
        """
        if not self.is_initialized():
            if not self.initialize():
                result = ProcessingResult()
                result.add_error("Processor not initialized")
                return result
        
        start_time = time.time()
        result = ProcessingResult()
        
        try:
            # Validate input
            if not self.validate_input(input_path):
                result.add_error(f"Invalid input file: {input_path}")
                return result
            
            input_path = Path(input_path)
            self.log_info(f"Processing document: {input_path.name}")
            
            # Convert document
            convert_result = self.converter.convert(str(input_path))
            
            if convert_result:
                # Extract markdown content
                markdown_content = convert_result.document.export_to_markdown()
                result.content = markdown_content
                
                # Extract basic metadata
                metadata = {
                    'source_file': str(input_path),
                    'docling_processed': True,
                    'content_length': len(markdown_content)
                }
                result.update_metadata(**metadata)
                
                self.log_success(f"Successfully processed document: {input_path.name}")
            else:
                result.add_error("Failed to convert document")
                
        except Exception as e:
            self.log_error(f"Error processing document {input_path}: {e}")
            result.add_error(str(e))
        
        result.processing_time = time.time() - start_time
        return result
    
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats."""
        return ['.pdf']
    
    def cleanup(self):
        """Clean up processor resources."""
        if self.converter:
            # Docling converter doesn't require explicit cleanup
            pass
        self._initialized = False
        self.log_info("Docling processor cleaned up")