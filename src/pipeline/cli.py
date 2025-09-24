"""Command-line interface for the document processing pipeline."""

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from .pipeline_manager import PipelineManager


app = typer.Typer(
    name="process-document",
    help="Document Processing Pipeline - Convert PDFs and images to structured Markdown with OCR and AI-powered descriptions",
    add_completion=False
)

console = Console()


@app.command()
def process_file(
    input_path: Path = typer.Argument(..., help="Path to input document (PDF, PNG, JPG, etc.)"),
    output_path: Optional[Path] = typer.Option(None, "--output", "-o", help="Output path for markdown file"),
    config_path: Optional[Path] = typer.Option(None, "--config", "-c", help="Path to configuration file"),
    open_report: bool = typer.Option(False, "--open-report", help="Open visual comparison report in browser")
):
    """Process a single document file."""
    try:
        console.print(f"[bold blue]Processing:[/bold blue] {input_path}")
        
        # Initialize pipeline manager
        manager = PipelineManager(config_path)
        
        # Process the file
        result = manager.process_single_file(input_path, output_path)
        
        if result.success:
            console.print(f"[bold green]✅ Success![/bold green] Processed in {result.processing_time:.2f}s")
            console.print(f"[dim]Output:[/dim] {result.output_file}")
            
            if result.comparison_report and open_report:
                import webbrowser
                webbrowser.open(f"file://{result.comparison_report}")
                console.print(f"[dim]Comparison report opened in browser[/dim]")
        else:
            console.print(f"[bold red]❌ Failed![/bold red]")
            for error in result.errors:
                console.print(f"[red]Error:[/red] {error}")
        
        # Clean up
        manager.cleanup()
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Unexpected error:[/red] {e}")
        sys.exit(1)


@app.command()
def process_directory(
    input_dir: Path = typer.Argument(..., help="Directory containing documents to process"),
    output_dir: Optional[Path] = typer.Option(None, "--output", "-o", help="Output directory for processed files"),
    config_path: Optional[Path] = typer.Option(None, "--config", "-c", help="Path to configuration file"),
    recursive: bool = typer.Option(True, "--recursive/--no-recursive", help="Process subdirectories recursively"),
    generate_report: bool = typer.Option(True, "--report/--no-report", help="Generate batch processing report")
):
    """Process all supported files in a directory."""
    try:
        console.print(f"[bold blue]Processing directory:[/bold blue] {input_dir}")
        
        # Initialize pipeline manager
        manager = PipelineManager(config_path)
        
        # Process directory
        results = manager.process_directory(input_dir, output_dir, recursive)
        
        if not results:
            console.print("[yellow]No files were processed[/yellow]")
            return
        
        # Show summary
        successful = sum(1 for r in results if r.success)
        failed = len(results) - successful
        total_time = sum(r.processing_time for r in results)
        
        console.print(f"\n[bold]Summary:[/bold]")
        console.print(f"  Total files: {len(results)}")
        console.print(f"  [green]Successful: {successful}[/green]")
        console.print(f"  [red]Failed: {failed}[/red]")
        console.print(f"  Total time: {total_time:.1f}s")
        console.print(f"  Average time: {total_time/len(results):.1f}s per file")
        
        # Generate report
        if generate_report:
            report_path = manager.generate_batch_report(results)
            if report_path.exists():
                console.print(f"[dim]Batch report: {report_path}[/dim]")
        
        # Export results
        json_path = manager.export_results_json(results)
        if json_path.exists():
            console.print(f"[dim]Results JSON: {json_path}[/dim]")
        
        # Clean up
        manager.cleanup()
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Unexpected error:[/red] {e}")
        sys.exit(1)


@app.command()
def process_list(
    file_list: Path = typer.Argument(..., help="Text file containing list of file paths (one per line)"),
    output_dir: Optional[Path] = typer.Option(None, "--output", "-o", help="Output directory for processed files"),
    config_path: Optional[Path] = typer.Option(None, "--config", "-c", help="Path to configuration file"),
    generate_report: bool = typer.Option(True, "--report/--no-report", help="Generate batch processing report")
):
    """Process files from a list (text file with one path per line)."""
    try:
        console.print(f"[bold blue]Processing file list:[/bold blue] {file_list}")
        
        # Initialize pipeline manager
        manager = PipelineManager(config_path)
        
        # Process files from list
        results = manager.process_file_list(file_list, output_dir)
        
        if not results:
            console.print("[yellow]No files were processed[/yellow]")
            return
        
        # Show detailed results table
        table = Table(title="Processing Results")
        table.add_column("File", style="cyan")
        table.add_column("Status", style="magenta")
        table.add_column("Time", justify="right", style="green")
        table.add_column("Images", justify="right")
        table.add_column("Errors", style="red")
        
        for result in results:
            file_name = Path(result.source_file).name if result.source_file else "Unknown"
            status = "✅ Success" if result.success else "❌ Failed"
            time_str = f"{result.processing_time:.1f}s"
            images_str = str(len(result.images))
            errors_str = "; ".join(result.errors[:1]) if result.errors else ""
            
            table.add_row(file_name, status, time_str, images_str, errors_str)
        
        console.print(table)
        
        # Generate report
        if generate_report:
            report_path = manager.generate_batch_report(results)
            if report_path.exists():
                console.print(f"[dim]Batch report: {report_path}[/dim]")
        
        # Clean up
        manager.cleanup()
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Unexpected error:[/red] {e}")
        sys.exit(1)


@app.command()
def config_info(
    config_path: Optional[Path] = typer.Option(None, "--config", "-c", help="Path to configuration file")
):
    """Show configuration information."""
    try:
        from ..utils import ConfigManager
        
        config_manager = ConfigManager(config_path)
        
        console.print("[bold]Configuration Information[/bold]")
        console.print(f"Config file: {config_manager.config_path}")
        console.print(f"File exists: {config_manager.config_path.exists()}")
        
        # Show key settings
        config = config_manager.config
        
        table = Table(title="Key Settings")
        table.add_column("Setting", style="cyan")
        table.add_column("Value", style="magenta")
        
        table.add_row("Output Directory", config.general.output_dir)
        table.add_row("Temp Directory", config.general.temp_dir)
        table.add_row("Log Level", config.logging.log_level)
        table.add_row("Max File Size", f"{config.general.max_file_size_mb}MB")
        table.add_row("Visual Inspection", "Enabled" if config.visual_inspection.enabled else "Disabled")
        table.add_row("SmolVLM Model", config.smolvlm.model_name)
        table.add_row("Pipeline Stages", ", ".join(config.pipeline.stages))
        
        console.print(table)
        
        # Validate paths
        errors = config_manager.validate_paths()
        if errors:
            console.print("\n[red]Validation Errors:[/red]")
            for error in errors:
                console.print(f"  [red]•[/red] {error}")
        else:
            console.print("\n[green]✅ All paths are valid[/green]")
        
    except Exception as e:
        console.print(f"[red]Error loading configuration:[/red] {e}")
        sys.exit(1)


def main():
    """Main entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()