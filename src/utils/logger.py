"""Logger utility for the document processing pipeline."""

import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional
from loguru import logger
from rich.console import Console
from rich.logging import RichHandler
from rich.traceback import install

# Install rich traceback handler
install(show_locals=True)


class Logger:
    """Enhanced logger with performance metrics and rich formatting."""
    
    def __init__(self, name: str = "DocumentProcessor", config: Optional[Dict[str, Any]] = None):
        """
        Initialize the logger.
        
        Args:
            name: Logger name
            config: Logging configuration dictionary
        """
        self.name = name
        self.config = config or {}
        self.console = Console()
        self.start_times: Dict[str, float] = {}
        
        # Configure loguru
        self._configure_logger()
    
    def _configure_logger(self):
        """Configure the loguru logger."""
        # Remove default handler
        logger.remove()
        
        # Console logging
        if self.config.get('console_logging', True):
            log_level = self.config.get('log_level', 'INFO')
            
            # Add rich handler for console
            logger.add(
                lambda msg: self.console.print(msg, end=""),
                level=log_level,
                format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
                       "<level>{level: <8}</level> | "
                       "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
                       "<level>{message}</level>",
                colorize=True,
            )
        
        # File logging
        if self.config.get('file_logging', False):
            log_file = self.config.get('log_file', 'processing.log')
            
            logger.add(
                log_file,
                level="DEBUG",
                format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
                rotation="10 MB",
                retention="1 week",
                compression="zip"
            )
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        logger.bind(name=self.name).info(message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        logger.bind(name=self.name).debug(message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        logger.bind(name=self.name).warning(message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        logger.bind(name=self.name).error(message, **kwargs)
    
    def success(self, message: str, **kwargs):
        """Log success message."""
        logger.bind(name=self.name).success(message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        logger.bind(name=self.name).critical(message, **kwargs)
    
    def start_timer(self, operation: str):
        """Start a timer for an operation."""
        self.start_times[operation] = time.time()
        self.info(f"Started: {operation}")
    
    def end_timer(self, operation: str) -> float:
        """
        End a timer and log the duration.
        
        Args:
            operation: Operation name
            
        Returns:
            Duration in seconds
        """
        if operation not in self.start_times:
            self.warning(f"Timer for '{operation}' was not started")
            return 0.0
        
        duration = time.time() - self.start_times[operation]
        del self.start_times[operation]
        
        self.success(f"Completed: {operation} (took {duration:.2f}s)")
        return duration
    
    def log_file_processing(self, file_path: str, stage: str, status: str = "processing"):
        """Log file processing status."""
        file_name = Path(file_path).name
        if status == "processing":
            self.info(f"📄 {stage}: {file_name}")
        elif status == "completed":
            self.success(f"✅ {stage}: {file_name}")
        elif status == "error":
            self.error(f"❌ {stage}: {file_name}")
        elif status == "skipped":
            self.warning(f"⏭️  {stage}: {file_name}")
    
    def log_metrics(self, metrics: Dict[str, Any]):
        """Log performance metrics."""
        if not self.config.get('performance_metrics', True):
            return
        
        self.info("📊 Performance Metrics:")
        for key, value in metrics.items():
            if isinstance(value, float):
                self.info(f"  {key}: {value:.2f}")
            else:
                self.info(f"  {key}: {value}")
    
    def log_config(self, config: Dict[str, Any]):
        """Log configuration settings."""
        self.info("⚙️  Configuration:")
        for key, value in config.items():
            if isinstance(value, dict):
                self.info(f"  {key}:")
                for sub_key, sub_value in value.items():
                    self.info(f"    {sub_key}: {sub_value}")
            else:
                self.info(f"  {key}: {value}")
    
    def log_error_details(self, error: Exception, context: Optional[str] = None):
        """Log detailed error information."""
        if not self.config.get('detailed_errors', True):
            self.error(f"Error: {str(error)}")
            return
        
        if context:
            self.error(f"Error in {context}: {str(error)}")
        else:
            self.error(f"Error: {str(error)}")
        
        # Log the traceback
        import traceback
        self.error(f"Traceback: {traceback.format_exc()}")
    
    def log_processing_summary(self, summary: Dict[str, Any]):
        """Log processing summary."""
        self.info("📋 Processing Summary:")
        
        total_files = summary.get('total_files', 0)
        processed_files = summary.get('processed_files', 0)
        failed_files = summary.get('failed_files', 0)
        skipped_files = summary.get('skipped_files', 0)
        total_time = summary.get('total_time', 0)
        
        self.info(f"  Total files: {total_files}")
        self.info(f"  Processed: {processed_files}")
        self.info(f"  Failed: {failed_files}")
        self.info(f"  Skipped: {skipped_files}")
        self.info(f"  Total time: {total_time:.2f}s")
        
        if total_files > 0:
            success_rate = (processed_files / total_files) * 100
            self.info(f"  Success rate: {success_rate:.1f}%")
        
        if processed_files > 0:
            avg_time = total_time / processed_files
            self.info(f"  Average time per file: {avg_time:.2f}s")
    
    def progress_bar(self, iterable, description: str = "Processing"):
        """
        Create a progress bar for iterables.
        
        Args:
            iterable: Iterable to wrap
            description: Description for the progress bar
            
        Returns:
            Rich progress bar
        """
        from rich.progress import Progress, TaskID, BarColumn, TextColumn, TimeRemainingColumn
        
        with Progress(
            TextColumn("[bold blue]{task.description}"),
            BarColumn(bar_width=None),
            "[progress.percentage]{task.percentage:>3.1f}%",
            "•",
            TimeRemainingColumn(),
            console=self.console,
        ) as progress:
            task = progress.add_task(description, total=len(iterable))
            for item in iterable:
                yield item
                progress.advance(task)
    
    def create_status(self, message: str):
        """
        Create a status spinner.
        
        Args:
            message: Status message
            
        Returns:
            Rich status context manager
        """
        from rich.status import Status
        return Status(message, console=self.console)
    
    def print_table(self, data: list[dict], title: str = ""):
        """
        Print data as a formatted table.
        
        Args:
            data: List of dictionaries to display
            title: Table title
        """
        from rich.table import Table
        
        if not data:
            self.warning("No data to display in table")
            return
        
        table = Table(title=title)
        
        # Add columns
        for column in data[0].keys():
            table.add_column(column, style="cyan")
        
        # Add rows
        for row in data:
            table.add_row(*[str(value) for value in row.values()])
        
        self.console.print(table)
    
    def print_panel(self, content: str, title: str = "", style: str = "blue"):
        """
        Print content in a styled panel.
        
        Args:
            content: Content to display
            title: Panel title
            style: Panel style
        """
        from rich.panel import Panel
        
        panel = Panel(content, title=title, style=style)
        self.console.print(panel)
    
    @classmethod
    def get_logger(cls, name: str = "DocumentProcessor", config: Optional[Dict[str, Any]] = None):
        """
        Get a logger instance.
        
        Args:
            name: Logger name
            config: Logging configuration
            
        Returns:
            Logger instance
        """
        return cls(name=name, config=config)