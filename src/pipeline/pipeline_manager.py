"""Pipeline manager for high-level operations and batch processing."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from ..utils import FileUtils
from .document_processor import DocumentProcessor, PipelineResult


class PipelineManager:
    """Manager for high-level pipeline operations."""
    
    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """
        Initialize pipeline manager.
        
        Args:
            config_path: Path to configuration file
        """
        self.processor = DocumentProcessor(config_path)
        self.logger = self.processor.logger
    
    def process_single_file(self, input_path: Union[str, Path], 
                           output_path: Optional[Union[str, Path]] = None) -> PipelineResult:
        """
        Process a single file.
        
        Args:
            input_path: Path to input file
            output_path: Optional output path
            
        Returns:
            PipelineResult object
        """
        return self.processor.process_document(input_path, output_path)
    
    def process_directory(self, input_dir: Union[str, Path],
                         output_dir: Optional[Union[str, Path]] = None,
                         recursive: bool = True) -> List[PipelineResult]:
        """
        Process all supported files in a directory.
        
        Args:
            input_dir: Input directory path
            output_dir: Optional output directory
            recursive: Whether to search recursively
            
        Returns:
            List of PipelineResult objects
        """
        input_dir = Path(input_dir)
        
        if not input_dir.exists() or not input_dir.is_dir():
            self.logger.error(f"Input directory not found: {input_dir}")
            return []
        
        # Find all supported files
        supported_files = FileUtils.find_files(
            input_dir,
            patterns=['*.pdf', '*.png', '*.jpg', '*.jpeg', '*.tiff'],
            recursive=recursive,
            max_size_mb=self.processor.config.general.max_file_size_mb
        )
        
        if not supported_files:
            self.logger.warning(f"No supported files found in: {input_dir}")
            return []
        
        self.logger.info(f"Found {len(supported_files)} files to process")
        
        # Process files
        return self.processor.process_multiple_documents(supported_files, output_dir)
    
    def process_file_list(self, file_list: Union[str, Path, List[Union[str, Path]]],
                         output_dir: Optional[Union[str, Path]] = None) -> List[PipelineResult]:
        """
        Process files from a list or file containing paths.
        
        Args:
            file_list: List of file paths or path to file containing paths
            output_dir: Optional output directory
            
        Returns:
            List of PipelineResult objects
        """
        if isinstance(file_list, (str, Path)):
            # Load file list from file
            list_path = Path(file_list)
            if not list_path.exists():
                self.logger.error(f"File list not found: {list_path}")
                return []
            
            try:
                with open(list_path, 'r', encoding='utf-8') as f:
                    if list_path.suffix.lower() == '.json':
                        file_paths = json.load(f)
                    else:
                        file_paths = [line.strip() for line in f if line.strip()]
            except Exception as e:
                self.logger.error(f"Error reading file list: {e}")
                return []
        else:
            file_paths = file_list
        
        # Validate files exist
        valid_files = []
        for file_path in file_paths:
            path = Path(file_path)
            if path.exists() and path.is_file():
                if FileUtils.is_supported_format(path):
                    valid_files.append(path)
                else:
                    self.logger.warning(f"Unsupported file format: {path}")
            else:
                self.logger.warning(f"File not found: {path}")
        
        if not valid_files:
            self.logger.warning("No valid files found to process")
            return []
        
        self.logger.info(f"Processing {len(valid_files)} files from list")
        
        return self.processor.process_multiple_documents(valid_files, output_dir)
    
    def generate_batch_report(self, results: List[PipelineResult], 
                            output_path: Optional[Union[str, Path]] = None) -> Path:
        """
        Generate a comprehensive report from batch processing results.
        
        Args:
            results: List of processing results
            output_path: Optional output path for report
            
        Returns:
            Path to generated report
        """
        try:
            if output_path is None:
                output_path = Path(self.processor.config.general.output_dir) / "batch_report.html"
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Generate report content
            html_content = self._generate_batch_report_html(results)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.logger.success(f"Batch report generated: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error generating batch report: {e}")
            return Path()
    
    def export_results_json(self, results: List[PipelineResult],
                           output_path: Optional[Union[str, Path]] = None) -> Path:
        """
        Export results to JSON file.
        
        Args:
            results: List of processing results
            output_path: Optional output path for JSON file
            
        Returns:
            Path to exported file
        """
        try:
            if output_path is None:
                output_path = Path(self.processor.config.general.output_dir) / "processing_results.json"
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Convert results to dictionaries
            results_data = {
                'timestamp': self._get_timestamp(),
                'total_files': len(results),
                'successful': sum(1 for r in results if r.success),
                'failed': sum(1 for r in results if not r.success),
                'results': [result.to_dict() for result in results]
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results_data, f, indent=2, ensure_ascii=False)
            
            self.logger.success(f"Results exported to JSON: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error exporting results: {e}")
            return Path()
    
    def get_processing_stats(self, results: List[PipelineResult]) -> Dict[str, Any]:
        """
        Get processing statistics from results.
        
        Args:
            results: List of processing results
            
        Returns:
            Statistics dictionary
        """
        if not results:
            return {}
        
        successful_results = [r for r in results if r.success]
        failed_results = [r for r in results if not r.success]
        
        stats = {
            'total_files': len(results),
            'successful': len(successful_results),
            'failed': len(failed_results),
            'success_rate': len(successful_results) / len(results) * 100 if results else 0,
            'total_processing_time': sum(r.processing_time for r in results),
            'average_processing_time': sum(r.processing_time for r in results) / len(results) if results else 0,
            'total_images_extracted': sum(len(r.images) for r in successful_results),
            'total_words_extracted': 0,  # Would need to count words in markdown_content
            'common_errors': {},
            'file_types': {}
        }
        
        # Count words in successful results
        for result in successful_results:
            if result.markdown_content:
                stats['total_words_extracted'] += len(result.markdown_content.split())
        
        # Analyze common errors
        all_errors = []
        for result in failed_results:
            all_errors.extend(result.errors)
        
        error_counts = {}
        for error in all_errors:
            # Simplify error messages for grouping
            error_type = error.split(':')[0] if ':' in error else error
            error_counts[error_type] = error_counts.get(error_type, 0) + 1
        
        stats['common_errors'] = dict(sorted(error_counts.items(), key=lambda x: x[1], reverse=True)[:5])
        
        # Analyze file types
        for result in results:
            if result.source_file:
                ext = Path(result.source_file).suffix.lower()
                stats['file_types'][ext] = stats['file_types'].get(ext, 0) + 1
        
        return stats
    
    def _generate_batch_report_html(self, results: List[PipelineResult]) -> str:
        """Generate HTML content for batch report."""
        stats = self.get_processing_stats(results)
        
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Batch Processing Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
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
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }}
        .stat-card {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border: 1px solid #e9ecef;
            text-align: center;
        }}
        .stat-value {{
            font-size: 32px;
            font-weight: bold;
            color: #007acc;
            margin-bottom: 5px;
        }}
        .stat-label {{
            color: #6c757d;
            font-size: 14px;
        }}
        .results-table {{
            width: 100%;
            border-collapse: collapse;
            margin: 30px 0;
        }}
        .results-table th,
        .results-table td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        .results-table th {{
            background-color: #007acc;
            color: white;
        }}
        .status-success {{
            color: #28a745;
            font-weight: bold;
        }}
        .status-failed {{
            color: #dc3545;
            font-weight: bold;
        }}
        .errors-list {{
            max-height: 300px;
            overflow-y: auto;
            background: #fff5f5;
            padding: 15px;
            border-radius: 5px;
            border-left: 4px solid #dc3545;
        }}
        .chart-container {{
            margin: 30px 0;
            text-align: center;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Batch Processing Report</h1>
        
        <div class="meta-info">
            <p><strong>Generated:</strong> {self._get_timestamp()}</p>
            <p><strong>Total Files Processed:</strong> {stats['total_files']}</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{stats['successful']}</div>
                <div class="stat-label">Successful</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{stats['failed']}</div>
                <div class="stat-label">Failed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{stats['success_rate']:.1f}%</div>
                <div class="stat-label">Success Rate</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{stats['total_processing_time']:.1f}s</div>
                <div class="stat-label">Total Time</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{stats['average_processing_time']:.1f}s</div>
                <div class="stat-label">Avg Time</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{stats['total_images_extracted']}</div>
                <div class="stat-label">Images Extracted</div>
            </div>
        </div>
        
        <h2>📋 Processing Results</h2>
        <table class="results-table">
            <thead>
                <tr>
                    <th>File Name</th>
                    <th>Status</th>
                    <th>Processing Time</th>
                    <th>Images</th>
                    <th>Errors</th>
                </tr>
            </thead>
            <tbody>
"""
        
        for result in results:
            file_name = Path(result.source_file).name if result.source_file else "Unknown"
            status_class = "status-success" if result.success else "status-failed"
            status_text = "Success" if result.success else "Failed"
            errors_text = "; ".join(result.errors[:2]) if result.errors else ""
            if len(result.errors) > 2:
                errors_text += f" (+{len(result.errors) - 2} more)"
            
            html += f"""
                <tr>
                    <td>{file_name}</td>
                    <td><span class="{status_class}">{status_text}</span></td>
                    <td>{result.processing_time:.1f}s</td>
                    <td>{len(result.images)}</td>
                    <td>{errors_text}</td>
                </tr>
"""
        
        html += """
            </tbody>
        </table>
        
        <h2>⚠️ Common Issues</h2>
"""
        
        if stats['common_errors']:
            html += '<div class="errors-list">'
            for error, count in stats['common_errors'].items():
                html += f'<p><strong>{error}</strong>: {count} occurrences</p>'
            html += '</div>'
        else:
            html += '<p>No common errors found.</p>'
        
        html += """
        <h2>📄 File Types Processed</h2>
        <ul>
"""
        
        for file_type, count in stats['file_types'].items():
            html += f'<li><strong>{file_type}</strong>: {count} files</li>'
        
        html += """
        </ul>
        
        <div style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; text-align: center; color: #6c757d;">
            <p>Report generated by Document Processing Pipeline</p>
        </div>
    </div>
</body>
</html>
"""
        
        return html
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def cleanup(self):
        """Clean up resources."""
        self.processor.cleanup()