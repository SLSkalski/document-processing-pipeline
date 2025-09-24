"""Configuration manager for the document processing pipeline."""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional, Union
from pydantic import BaseModel, Field, validator


class GeneralConfig(BaseModel):
    """General configuration settings."""
    temp_dir: str = "./temp"
    output_dir: str = "./output"
    log_level: str = "INFO"
    max_file_size_mb: int = 100
    supported_formats: list[str] = ["pdf", "png", "jpg", "jpeg", "tiff"]


class DoclingConfig(BaseModel):
    """Docling2 configuration settings."""
    output_format: str = "markdown"
    preserve_images: bool = True
    extract_tables: bool = True
    table_format: str = "markdown"
    image_extraction_dpi: int = 300
    ocr_enabled: bool = True


class RapidOCRConfig(BaseModel):
    """RapidOCR3 configuration settings."""
    use_angle_cls: bool = True
    use_text_classifier: bool = True
    confidence_threshold: float = 0.7
    text_detection_threshold: float = 0.3
    text_recognition_threshold: float = 0.5

    @validator('confidence_threshold', 'text_detection_threshold', 'text_recognition_threshold')
    def validate_threshold(cls, v):
        if not 0.0 <= v <= 1.0:
            raise ValueError('Threshold values must be between 0.0 and 1.0')
        return v


class SmolVLMConfig(BaseModel):
    """SmolVLM4 configuration settings."""
    model_name: str = "HuggingFaceTB/SmolVLM-Instruct"
    device: str = "auto"
    max_length: int = 512
    temperature: float = 0.3
    batch_size: int = 1
    cache_dir: str = "./models"

    @validator('temperature')
    def validate_temperature(cls, v):
        if not 0.0 <= v <= 2.0:
            raise ValueError('Temperature must be between 0.0 and 2.0')
        return v


class VisualInspectionConfig(BaseModel):
    """Visual inspection configuration settings."""
    enabled: bool = True
    auto_open_comparison: bool = False
    highlight_differences: bool = True
    export_comparison_html: bool = True
    thumbnail_size: list[int] = [300, 400]


class PipelineConfig(BaseModel):
    """Pipeline configuration settings."""
    stages: list[str] = ["pdf_extraction", "ocr_processing", "image_analysis", 
                        "markdown_generation", "visual_inspection"]
    parallel_processing: bool = False
    chunk_size: int = 10
    
    class ErrorHandlingConfig(BaseModel):
        continue_on_error: bool = True
        retry_attempts: int = 3
        fallback_to_basic_extraction: bool = True
    
    error_handling: ErrorHandlingConfig = ErrorHandlingConfig()


class OutputConfig(BaseModel):
    """Output configuration settings."""
    create_subdirectories: bool = True
    preserve_directory_structure: bool = True
    markdown_extensions: list[str] = [".md", ".markdown"]
    include_metadata: bool = True
    generate_summary: bool = True
    
    class FormatConfig(BaseModel):
        class MarkdownConfig(BaseModel):
            enabled: bool = True
            include_images: bool = True
            image_format: str = "base64"  # base64, link, embed
        
        class JSONConfig(BaseModel):
            enabled: bool = False
            structured_data: bool = True
        
        class HTMLConfig(BaseModel):
            enabled: bool = False
            theme: str = "default"
        
        markdown: MarkdownConfig = MarkdownConfig()
        json: JSONConfig = JSONConfig()
        html: HTMLConfig = HTMLConfig()
    
    formats: FormatConfig = FormatConfig()


class LoggingConfig(BaseModel):
    """Logging configuration settings."""
    file_logging: bool = True
    log_file: str = "processing.log"
    console_logging: bool = True
    detailed_errors: bool = True
    performance_metrics: bool = True


class AppConfig(BaseModel):
    """Main application configuration."""
    general: GeneralConfig = GeneralConfig()
    docling: DoclingConfig = DoclingConfig()
    rapidocr: RapidOCRConfig = RapidOCRConfig()
    smolvlm: SmolVLMConfig = SmolVLMConfig()
    visual_inspection: VisualInspectionConfig = VisualInspectionConfig()
    pipeline: PipelineConfig = PipelineConfig()
    output: OutputConfig = OutputConfig()
    logging: LoggingConfig = LoggingConfig()


class ConfigManager:
    """Manages configuration loading and validation."""
    
    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """
        Initialize the configuration manager.
        
        Args:
            config_path: Path to the configuration file. If None, looks for config.yaml
        """
        self.config_path = self._resolve_config_path(config_path)
        self.config = self._load_config()
    
    def _resolve_config_path(self, config_path: Optional[Union[str, Path]]) -> Path:
        """Resolve the configuration file path."""
        if config_path is None:
            # Look for config.yaml in current directory and parent directories
            current_dir = Path.cwd()
            for parent in [current_dir] + list(current_dir.parents):
                config_file = parent / "config.yaml"
                if config_file.exists():
                    return config_file
            
            # Fallback to default config in current directory
            return Path("config.yaml")
        
        return Path(config_path).resolve()
    
    def _load_config(self) -> AppConfig:
        """Load and validate the configuration."""
        if not self.config_path.exists():
            print(f"Configuration file not found at {self.config_path}")
            print("Using default configuration.")
            return AppConfig()
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
            
            if config_data is None:
                config_data = {}
            
            return AppConfig(**config_data)
            
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in configuration file: {e}")
        except Exception as e:
            raise ValueError(f"Error loading configuration: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.
        
        Args:
            key: The configuration key (e.g., 'general.temp_dir')
            default: Default value if key is not found
            
        Returns:
            The configuration value
        """
        keys = key.split('.')
        current = self.config.dict()
        
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return default
        
        return current
    
    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value using dot notation.
        
        Args:
            key: The configuration key (e.g., 'general.temp_dir')
            value: The value to set
        """
        keys = key.split('.')
        config_dict = self.config.dict()
        current = config_dict
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
        self.config = AppConfig(**config_dict)
    
    def save(self, path: Optional[Union[str, Path]] = None) -> None:
        """
        Save the current configuration to a file.
        
        Args:
            path: Path to save the configuration. If None, uses the original path.
        """
        save_path = Path(path) if path else self.config_path
        
        with open(save_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config.dict(), f, default_flow_style=False, indent=2)
    
    def create_directories(self) -> None:
        """Create necessary directories based on configuration."""
        directories = [
            self.config.general.temp_dir,
            self.config.general.output_dir,
            self.config.smolvlm.cache_dir,
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def validate_paths(self) -> list[str]:
        """
        Validate that required paths exist and are accessible.
        
        Returns:
            List of validation errors
        """
        errors = []
        
        # Check if directories can be created
        test_dirs = [
            self.config.general.temp_dir,
            self.config.general.output_dir,
        ]
        
        for directory in test_dirs:
            try:
                Path(directory).mkdir(parents=True, exist_ok=True)
            except PermissionError:
                errors.append(f"Permission denied creating directory: {directory}")
            except Exception as e:
                errors.append(f"Error creating directory {directory}: {e}")
        
        return errors
    
    def __getattr__(self, name: str) -> Any:
        """Allow direct access to configuration sections."""
        if hasattr(self.config, name):
            return getattr(self.config, name)
        raise AttributeError(f"Configuration section '{name}' not found")