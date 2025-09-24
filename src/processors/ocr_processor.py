"""OCR processor using RapidOCR3."""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union, Tuple
import numpy as np
from PIL import Image

from rapidocr import RapidOCR

from .base_processor import BaseProcessor, ProcessingResult
from ..utils import ImageUtils


class OCRProcessor(BaseProcessor):
    """Processor for OCR using RapidOCR3."""
    
    def __init__(self, config: Dict[str, Any] = None, logger=None):
        """
        Initialize OCR processor.
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        super().__init__(config, logger)
        self.ocr_engine = None
    
    def initialize(self) -> bool:
        """
        Initialize the RapidOCR engine.
        
        Returns:
            True if initialization successful
        """
        try:
            self.log_info("Initializing RapidOCR processor...")
            
            # Get configuration parameters
            use_angle_cls = self.config.get('use_angle_cls', True)
            use_text_classifier = self.config.get('use_text_classifier', True)
            
            # Initialize RapidOCR
            self.ocr_engine = RapidOCR(
                det_use_cuda=False,  # Use CPU for compatibility
                rec_use_cuda=False,
                cls_use_cuda=False,
                use_angle_cls=use_angle_cls,
                use_text_classifier=use_text_classifier,
            )
            
            self._initialized = True
            self.log_success("RapidOCR processor initialized successfully")
            return True
            
        except Exception as e:
            self.log_error(f"Failed to initialize RapidOCR processor: {e}")
            return False
    
    def process(self, input_path: Union[str, Path], **kwargs) -> ProcessingResult:
        """
        Process an image or document using OCR.
        
        Args:
            input_path: Path to input image/document
            **kwargs: Additional processing parameters
                - enhance_image: Whether to enhance image for better OCR (default: True)
                - confidence_threshold: Minimum confidence for text detection (default: 0.7)
            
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
            self.log_info(f"Processing with OCR: {input_path.name}")
            
            # Load and preprocess image
            image = ImageUtils.load_image(input_path)
            
            # Enhance image for better OCR if requested
            if kwargs.get('enhance_image', True):
                image = ImageUtils.normalize_image_for_ocr(image)
            
            # Perform OCR
            ocr_result = self.ocr_engine(np.array(image))
            
            if ocr_result:
                # Process OCR results
                text_content, text_regions = self._process_ocr_result(
                    ocr_result, 
                    kwargs.get('confidence_threshold', self.config.get('confidence_threshold', 0.7))
                )
                
                result.content = text_content
                
                # Add text regions as metadata
                result.update_metadata(
                    text_regions=text_regions,
                    total_text_regions=len(text_regions),
                    ocr_engine="RapidOCR3"
                )
                
                # Add image information
                image_stats = ImageUtils.get_image_stats(image)
                result.update_metadata(image_stats=image_stats)
                
                self.log_success(f"OCR completed: {input_path.name} - Found {len(text_regions)} text regions")
            else:
                result.add_warning("No text found in image")
                result.content = ""
                
        except Exception as e:
            self.log_error(f"Error processing with OCR {input_path}: {e}")
            result.add_error(str(e))
        
        result.processing_time = time.time() - start_time
        return result
    
    def process_region(self, image: Image.Image, region: Tuple[int, int, int, int]) -> Optional[str]:
        """
        Process a specific region of an image.
        
        Args:
            image: PIL Image object
            region: Bounding box (x, y, width, height)
            
        Returns:
            Extracted text or None if failed
        """
        if not self.is_initialized():
            if not self.initialize():
                return None
        
        try:
            # Crop image to region
            x, y, w, h = region
            cropped_image = ImageUtils.crop_image(image, (x, y, x + w, y + h))
            
            # Enhance for OCR
            cropped_image = ImageUtils.normalize_image_for_ocr(cropped_image)
            
            # Perform OCR
            ocr_result = self.ocr_engine(np.array(cropped_image))
            
            if ocr_result:
                # Extract text only
                text_parts = []
                for detection in ocr_result:
                    if len(detection) >= 2:
                        text = detection[1]
                        confidence = detection[2] if len(detection) > 2 else 1.0
                        
                        # Check confidence threshold
                        confidence_threshold = self.config.get('confidence_threshold', 0.7)
                        if confidence >= confidence_threshold:
                            text_parts.append(text)
                
                return ' '.join(text_parts) if text_parts else None
            
        except Exception as e:
            self.log_warning(f"Failed to process region: {e}")
        
        return None
    
    def _process_ocr_result(self, ocr_result: List, confidence_threshold: float = 0.7) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Process raw OCR results.
        
        Args:
            ocr_result: Raw OCR result from RapidOCR
            confidence_threshold: Minimum confidence for including text
            
        Returns:
            Tuple of (combined_text, text_regions)
        """
        text_parts = []
        text_regions = []
        
        try:
            for i, detection in enumerate(ocr_result):
                if len(detection) >= 2:
                    bbox = detection[0]  # Bounding box points
                    text = detection[1]  # Detected text
                    confidence = detection[2] if len(detection) > 2 else 1.0  # Confidence score
                    
                    # Skip low confidence detections
                    if confidence < confidence_threshold:
                        continue
                    
                    text_parts.append(text)
                    
                    # Convert bbox points to rectangle format
                    if bbox and len(bbox) == 4:
                        # bbox is typically [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
                        x_coords = [point[0] for point in bbox]
                        y_coords = [point[1] for point in bbox]
                        
                        x_min, x_max = min(x_coords), max(x_coords)
                        y_min, y_max = min(y_coords), max(y_coords)
                        
                        text_regions.append({
                            'id': i,
                            'text': text,
                            'confidence': confidence,
                            'bbox': {
                                'x': x_min,
                                'y': y_min,
                                'width': x_max - x_min,
                                'height': y_max - y_min,
                                'points': bbox
                            }
                        })
            
            # Sort text regions by position (top to bottom, left to right)
            text_regions.sort(key=lambda r: (r['bbox']['y'], r['bbox']['x']))
            
            # Combine text with line breaks
            combined_text = '\n'.join(text_parts)
            
        except Exception as e:
            self.log_error(f"Error processing OCR result: {e}")
            combined_text = ""
            text_regions = []
        
        return combined_text, text_regions
    
    def detect_text_regions(self, image: Image.Image) -> List[Tuple[int, int, int, int]]:
        """
        Detect text regions without performing full OCR.
        
        Args:
            image: PIL Image object
            
        Returns:
            List of bounding boxes (x, y, width, height)
        """
        try:
            # Use OpenCV-based text region detection as fallback
            regions = ImageUtils.detect_text_regions(image)
            
            # If RapidOCR is available and initialized, use it for more accurate detection
            if self.is_initialized():
                try:
                    # Run OCR to get bounding boxes
                    ocr_result = self.ocr_engine(np.array(image))
                    
                    if ocr_result:
                        rapid_regions = []
                        for detection in ocr_result:
                            if len(detection) >= 3:
                                bbox = detection[0]
                                confidence = detection[2]
                                
                                # Only include high-confidence detections
                                if confidence >= self.config.get('text_detection_threshold', 0.3):
                                    # Convert bbox to (x, y, width, height)
                                    x_coords = [point[0] for point in bbox]
                                    y_coords = [point[1] for point in bbox]
                                    
                                    x_min, x_max = min(x_coords), max(x_coords)
                                    y_min, y_max = min(y_coords), max(y_coords)
                                    
                                    rapid_regions.append((
                                        int(x_min), int(y_min),
                                        int(x_max - x_min), int(y_max - y_min)
                                    ))
                        
                        # Use RapidOCR results if available
                        if rapid_regions:
                            regions = rapid_regions
                    
                except Exception as e:
                    self.log_warning(f"Failed to use RapidOCR for text detection: {e}")
            
            return regions
            
        except Exception as e:
            self.log_error(f"Error detecting text regions: {e}")
            return []
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats."""
        return ['.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp', '.webp']
    
    def cleanup(self):
        """Clean up processor resources."""
        if self.ocr_engine:
            # RapidOCR doesn't require explicit cleanup
            self.ocr_engine = None
        self._initialized = False
        self.log_info("OCR processor cleaned up")