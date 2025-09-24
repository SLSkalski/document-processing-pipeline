"""Base processor class for document processing pipeline."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel


class ProcessingResult(BaseModel):
    """Result of document processing."""
    
    success: bool = True
    content: Optional[str] = None
    images: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = {}
    errors: List[str] = []
    warnings: List[str] = []
    processing_time: float = 0.0
    
    def add_error(self, error: str):
        """Add an error message."""
        self.errors.append(error)
        self.success = False
    
    def add_warning(self, warning: str):
        """Add a warning message."""
        self.warnings.append(warning)
    
    def add_image(self, image_data: Dict[str, Any]):
        """Add image data."""
        self.images.append(image_data)
    
    def update_metadata(self, **kwargs):
        """Update metadata."""
        self.metadata.update(kwargs)


class BaseProcessor(ABC):
    """Base class for document processors."""
    
    def __init__(self, config: Dict[str, Any] = None, logger=None):
        """
        Initialize the processor.
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        self.config = config or {}
        self.logger = logger
        self._initialized = False
    
    @abstractmethod
    def initialize(self) -> bool:
        """
        Initialize the processor.
        
        Returns:
            True if initialization successful
        """
        pass
    
    @abstractmethod
    def process(self, input_path: Union[str, Path], **kwargs) -> ProcessingResult:
        """
        Process a document.
        
        Args:
            input_path: Path to input document
            **kwargs: Additional processing parameters
            
        Returns:
            ProcessingResult object
        """
        pass
    
    @abstractmethod
    def cleanup(self):
        """Clean up processor resources."""
        pass
    
    def is_initialized(self) -> bool:
        """Check if processor is initialized."""
        return self._initialized
    
    def validate_input(self, input_path: Union[str, Path]) -> bool:
        """
        Validate input file.
        
        Args:
            input_path: Path to input file
            
        Returns:
            True if input is valid
        """
        path = Path(input_path)
        
        if not path.exists():
            if self.logger:
                self.logger.error(f"Input file does not exist: {path}")
            return False
        
        if not path.is_file():
            if self.logger:
                self.logger.error(f"Input path is not a file: {path}")
            return False
        
        return True
    
    def get_supported_formats(self) -> List[str]:
        """
        Get list of supported file formats.
        
        Returns:
            List of supported file extensions
        """
        return ['.pdf', '.png', '.jpg', '.jpeg', '.tiff']
    
    def log_info(self, message: str):
        """Log info message."""
        if self.logger:
            self.logger.info(message)
    
    def log_debug(self, message: str):
        """Log debug message."""
        if self.logger:
            self.logger.debug(message)
    
    def log_warning(self, message: str):
        """Log warning message."""
        if self.logger:
            self.logger.warning(message)
    
    def log_error(self, message: str):
        """Log error message."""
        if self.logger:
            self.logger.error(message)
    
    def log_success(self, message: str):
        """Log success message."""
        if self.logger:
            self.logger.success(message)
    
    def start_timer(self, operation: str):
        """Start timing an operation."""
        if self.logger:
            self.logger.start_timer(operation)
    
    def end_timer(self, operation: str) -> float:
        """End timing an operation."""
        if self.logger:
            return self.logger.end_timer(operation)
        return 0.0