"""Main document processor that orchestrates the processing pipeline."""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from ..processors import DoclingProcessor, OCRProcessor, VLMProcessor, ProcessingResult
from ..utils import ConfigManager, Logger, FileUtils
from ..visualization import VisualInspector


class PipelineResult:
    """Result of pipeline processing."""
    
    def __init__(self):
        self.success = True
        self.source_file = ""
        self.output_file = ""
        self.markdown_content = ""
        self.images = []
        self.metadata = {}
        self.errors = []
        self.warnings = []
        self.processing_time = 0.0
        self.comparison_report = ""
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            'success': self.success,
            'source_file': self.source_file,
            'output_file': self.output_file,
            'markdown_content': self.markdown_content,
            'images': self.images,
            'metadata': self.metadata,
            'errors': self.errors,
            'warnings': self.warnings,
            'processing_time': self.processing_time,
            'comparison_report': self.comparison_report
        }


class DocumentProcessor:
    """Main document processor that orchestrates the pipeline."""
    
    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """
        Initialize the document processor.
        
        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        self.config_manager = ConfigManager(config_path)
        self.config = self.config_manager.config
        
        # Initialize logger
        self.logger = Logger.get_logger(
            "DocumentProcessor",
            self.config.logging.dict()
        )
        
        # Create directories
        self.config_manager.create_directories()
        
        # Initialize processors
        self.docling_processor = None
        self.ocr_processor = None
        self.vlm_processor = None
        self.visual_inspector = None
        
        # Initialize processors based on configuration
        self._initialize_processors()
        
        self.logger.success("Document processor initialized successfully")
    
    def _initialize_processors(self):
        """Initialize all processors."""
        try:
            # Initialize Docling processor
            self.docling_processor = DoclingProcessor(
                config=self.config.docling.dict(),
                logger=self.logger
            )
            
            # Initialize OCR processor
            self.ocr_processor = OCRProcessor(
                config=self.config.rapidocr.dict(),
                logger=self.logger
            )
            
            # Initialize VLM processor
            self.vlm_processor = VLMProcessor(
                config=self.config.smolvlm.dict(),
                logger=self.logger
            )
            
            # Initialize visual inspector
            self.visual_inspector = VisualInspector(
                config=self.config.visual_inspection.dict(),
                logger=self.logger
            )
            
        except Exception as e:
            self.logger.error(f"Error initializing processors: {e}")
    
    def process_document(self, input_path: Union[str, Path], 
                        output_path: Optional[Union[str, Path]] = None,
                        **kwargs) -> PipelineResult:
        """
        Process a single document through the pipeline.
        
        Args:
            input_path: Path to input document
            output_path: Optional output path for markdown file
            **kwargs: Additional processing parameters
            
        Returns:
            PipelineResult object
        """
        start_time = time.time()
        result = PipelineResult()
        
        try:
            input_path = Path(input_path)
            result.source_file = str(input_path)
            
            self.logger.info(f"Starting pipeline processing: {input_path.name}")
            
            # Validate input
            if not FileUtils.is_supported_format(input_path):
                result.success = False
                result.errors.append(f"Unsupported file format: {input_path.suffix}")
                return result
            
            # Check file size
            max_size_mb = self.config.general.max_file_size_mb
            if FileUtils.get_file_size_mb(input_path) > max_size_mb:
                result.success = False
                result.errors.append(f"File too large: {FileUtils.get_file_size_mb(input_path):.1f}MB > {max_size_mb}MB")
                return result
            
            # Process through pipeline stages
            pipeline_stages = self.config.pipeline.stages
            
            for stage in pipeline_stages:
                try:
                    self.logger.info(f"Processing stage: {stage}")
                    
                    if stage == "pdf_extraction":
                        stage_result = self._process_pdf_extraction(input_path)
                    elif stage == "ocr_processing":
                        stage_result = self._process_ocr(input_path, result)
                    elif stage == "image_analysis":
                        stage_result = self._process_image_analysis(result)
                    elif stage == "markdown_generation":
                        stage_result = self._finalize_markdown(result)
                    elif stage == "visual_inspection":
                        stage_result = self._create_visual_inspection(input_path, result)
                    else:
                        self.logger.warning(f"Unknown pipeline stage: {stage}")
                        continue
                    
                    # Merge stage results
                    if stage_result:
                        self._merge_stage_result(result, stage_result)
                    
                except Exception as e:
                    error_msg = f"Error in stage {stage}: {e}"
                    self.logger.error(error_msg)
                    result.errors.append(error_msg)
                    
                    if not self.config.pipeline.error_handling.continue_on_error:
                        result.success = False
                        break
            
            # Save output if successful
            if result.success and result.markdown_content:
                output_file = self._save_markdown_output(input_path, result.markdown_content, output_path)
                result.output_file = str(output_file)
            
            result.processing_time = time.time() - start_time
            
            if result.success:
                self.logger.success(f"Pipeline completed: {input_path.name} ({result.processing_time:.2f}s)")
            else:
                self.logger.error(f"Pipeline failed: {input_path.name}")
            
        except Exception as e:
            self.logger.error(f"Unexpected error in pipeline: {e}")
            result.success = False
            result.errors.append(str(e))
            result.processing_time = time.time() - start_time
        
        return result
    
    def _process_pdf_extraction(self, input_path: Path) -> Optional[ProcessingResult]:
        """Process PDF extraction stage."""
        try:
            if input_path.suffix.lower() == '.pdf':
                if not self.docling_processor.is_initialized():
                    if not self.docling_processor.initialize():
                        return None
                
                return self.docling_processor.process(input_path)
            else:
                # For non-PDF files, create a basic result
                result = ProcessingResult()
                result.content = ""
                result.update_metadata(file_type="non-pdf")
                return result
        except Exception as e:
            self.logger.error(f"Error in PDF extraction: {e}")
            return None
    
    def _process_ocr(self, input_path: Path, current_result: PipelineResult) -> Optional[ProcessingResult]:
        """Process OCR stage."""
        try:
            # Skip OCR if we already have good content from Docling
            if current_result.markdown_content and len(current_result.markdown_content.strip()) > 100:
                self.logger.info("Skipping OCR - sufficient content from PDF extraction")
                return None
            
            # Process with OCR for image files or PDFs with little content
            if (input_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.tiff'] or 
                len(current_result.markdown_content.strip()) < 100):
                
                if not self.ocr_processor.is_initialized():
                    if not self.ocr_processor.initialize():
                        return None
                
                return self.ocr_processor.process(input_path)
            
        except Exception as e:
            self.logger.error(f"Error in OCR processing: {e}")
            return None
    
    def _process_image_analysis(self, current_result: PipelineResult) -> Optional[ProcessingResult]:
        """Process image analysis stage."""
        try:
            if not current_result.images:
                self.logger.info("No images to analyze")
                return None
            
            if not self.vlm_processor.is_initialized():
                if not self.vlm_processor.initialize():
                    return None
            
            # Enhance images with descriptions
            enhanced_images = self.vlm_processor.describe_document_images(current_result.images)
            
            # Create a result with enhanced images
            result = ProcessingResult()
            result.images = enhanced_images
            result.update_metadata(image_analysis_completed=True)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in image analysis: {e}")
            return None
    
    def _finalize_markdown(self, current_result: PipelineResult) -> Optional[ProcessingResult]:
        """Finalize markdown content."""
        try:
            # Combine all content sources
            markdown_parts = []
            
            if current_result.markdown_content:
                markdown_parts.append(current_result.markdown_content)
            
            # Add image descriptions to markdown if available
            if current_result.images:
                for i, img_data in enumerate(current_result.images):
                    if 'description' in img_data and img_data['description']:
                        markdown_parts.append(f"\n## Image {i+1}\n")
                        if 'caption' in img_data and img_data['caption']:
                            markdown_parts.append(f"**Caption:** {img_data['caption']}\n")
                        markdown_parts.append(f"**Description:** {img_data['description']}\n")
            
            final_markdown = "\n".join(markdown_parts)
            
            result = ProcessingResult()
            result.content = final_markdown
            result.update_metadata(markdown_finalized=True)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error finalizing markdown: {e}")
            return None
    
    def _create_visual_inspection(self, input_path: Path, current_result: PipelineResult) -> Optional[ProcessingResult]:
        """Create visual inspection report."""
        try:
            if not self.config.visual_inspection.enabled:
                return None
            
            if input_path.suffix.lower() != '.pdf':
                return None  # Only create comparisons for PDFs
            
            # Create comparison
            comparison_data = self.visual_inspector.compare_pdf_to_markdown(
                input_path,
                current_result.markdown_content,
                current_result.images,
                current_result.metadata
            )
            
            if comparison_data:
                # Generate HTML report
                html_report = self.visual_inspector.create_html_report(comparison_data)
                
                # Auto-open if configured
                if self.config.visual_inspection.auto_open_comparison and html_report.exists():
                    self.visual_inspector.open_comparison(html_report)
                
                result = ProcessingResult()
                result.update_metadata(
                    comparison_report=str(html_report),
                    visual_inspection_completed=True
                )
                
                # Store report path in pipeline result
                current_result.comparison_report = str(html_report)
                
                return result
        
        except Exception as e:
            self.logger.error(f"Error in visual inspection: {e}")
            return None
    
    def _merge_stage_result(self, pipeline_result: PipelineResult, stage_result: ProcessingResult):
        """Merge stage result into pipeline result."""
        try:
            # Update content if provided
            if stage_result.content:
                pipeline_result.markdown_content = stage_result.content
            
            # Merge images
            if stage_result.images:
                pipeline_result.images = stage_result.images
            
            # Merge metadata
            pipeline_result.metadata.update(stage_result.metadata)
            
            # Merge errors and warnings
            pipeline_result.errors.extend(stage_result.errors)
            pipeline_result.warnings.extend(stage_result.warnings)
            
            # Update success status
            if not stage_result.success:
                pipeline_result.success = False
                
        except Exception as e:
            self.logger.error(f"Error merging stage result: {e}")
    
    def _save_markdown_output(self, input_path: Path, markdown_content: str, 
                            output_path: Optional[Union[str, Path]] = None) -> Path:
        """Save markdown content to file."""
        try:
            if output_path is None:
                output_dir = Path(self.config.general.output_dir)
                if self.config.output.create_subdirectories:
                    output_dir = output_dir / input_path.stem
                
                output_dir.mkdir(parents=True, exist_ok=True)
                output_path = output_dir / f"{input_path.stem}.md"
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Add metadata header if configured
            content = markdown_content
            if self.config.output.include_metadata:
                metadata_header = self._generate_metadata_header(input_path)
                content = metadata_header + "\n\n" + markdown_content
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.logger.success(f"Markdown saved: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error saving markdown: {e}")
            return Path()
    
    def _generate_metadata_header(self, input_path: Path) -> str:
        """Generate metadata header for markdown file."""
        from datetime import datetime
        
        metadata = [
            "---",
            f"title: {input_path.stem}",
            f"source_file: {input_path.name}",
            f"processed_at: {datetime.now().isoformat()}",
            f"processor: Document Processing Pipeline v{self.config_manager.config.general.get('version', '0.1.0')}",
            "---"
        ]
        
        return "\n".join(metadata)
    
    def process_multiple_documents(self, input_paths: List[Union[str, Path]],
                                 output_dir: Optional[Union[str, Path]] = None) -> List[PipelineResult]:
        """
        Process multiple documents.
        
        Args:
            input_paths: List of input document paths
            output_dir: Optional output directory
            
        Returns:
            List of PipelineResult objects
        """
        results = []
        
        self.logger.info(f"Processing {len(input_paths)} documents")
        
        for i, input_path in enumerate(input_paths):
            try:
                self.logger.info(f"Processing document {i+1}/{len(input_paths)}: {Path(input_path).name}")
                
                output_path = None
                if output_dir:
                    output_path = Path(output_dir) / f"{Path(input_path).stem}.md"
                
                result = self.process_document(input_path, output_path)
                results.append(result)
                
            except Exception as e:
                self.logger.error(f"Error processing {input_path}: {e}")
                error_result = PipelineResult()
                error_result.success = False
                error_result.source_file = str(input_path)
                error_result.errors.append(str(e))
                results.append(error_result)
        
        # Log summary
        successful = sum(1 for r in results if r.success)
        failed = len(results) - successful
        
        self.logger.info(f"Batch processing completed: {successful} successful, {failed} failed")
        
        return results
    
    def cleanup(self):
        """Clean up all processors."""
        try:
            if self.docling_processor:
                self.docling_processor.cleanup()
            
            if self.ocr_processor:
                self.ocr_processor.cleanup()
                
            if self.vlm_processor:
                self.vlm_processor.cleanup()
            
            self.logger.info("Document processor cleaned up")
            
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")