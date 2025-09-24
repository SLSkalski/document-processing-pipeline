#!/usr/bin/env python3
"""
Batch processing example for the document processing pipeline.

This example shows how to process multiple documents in a directory
and generate comprehensive reports.
"""

import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from pipeline import PipelineManager


def main():
    """Main example function."""
    
    # Directory containing documents to process
    input_directory = Path("sample_documents")
    output_directory = Path("processed_output")
    
    if not input_directory.exists():
        print(f"❌ Sample directory not found: {input_directory}")
        print("📁 Please create a 'sample_documents' directory with PDF/image files")
        return 1
    
    print(f"🔄 Processing documents from: {input_directory}")
    print(f"📁 Output directory: {output_directory}")
    
    try:
        # Initialize the pipeline manager
        manager = PipelineManager()
        
        # Process all files in the directory
        results = manager.process_directory(
            input_directory,
            output_directory,
            recursive=True
        )
        
        if not results:
            print("⚠️  No files were processed")
            return 0
        
        # Analyze results
        successful = [r for r in results if r.success]
        failed = [r for r in results if not r.success]
        
        print(f"\n📊 Processing Summary:")
        print(f"   Total files: {len(results)}")
        print(f"   ✅ Successful: {len(successful)}")
        print(f"   ❌ Failed: {len(failed)}")
        
        if successful:
            total_time = sum(r.processing_time for r in successful)
            avg_time = total_time / len(successful)
            total_images = sum(len(r.images) for r in successful)
            
            print(f"   ⏱️  Total processing time: {total_time:.1f}s")
            print(f"   📈 Average time per file: {avg_time:.1f}s")
            print(f"   🖼️  Total images extracted: {total_images}")
        
        # Show failed files
        if failed:
            print(f"\n❌ Failed files:")
            for result in failed[:5]:  # Show first 5 failed files
                file_name = Path(result.source_file).name if result.source_file else "Unknown"
                error_summary = result.errors[0] if result.errors else "Unknown error"
                print(f"   • {file_name}: {error_summary}")
            
            if len(failed) > 5:
                print(f"   ... and {len(failed) - 5} more")
        
        # Generate and save reports
        print(f"\n📋 Generating reports...")
        
        # Generate HTML batch report
        report_path = manager.generate_batch_report(results)
        if report_path.exists():
            print(f"   📄 HTML Report: {report_path}")
            
            # Ask if user wants to open the report
            response = input("\nOpen batch report in browser? [y/N]: ")
            if response.lower() in ['y', 'yes']:
                import webbrowser
                webbrowser.open(f"file://{report_path}")
        
        # Export results to JSON
        json_path = manager.export_results_json(results)
        if json_path.exists():
            print(f"   📊 JSON Results: {json_path}")
        
        # Get detailed statistics
        stats = manager.get_processing_stats(results)
        
        print(f"\n📈 Detailed Statistics:")
        print(f"   Success rate: {stats['success_rate']:.1f}%")
        print(f"   Total words extracted: {stats['total_words_extracted']:,}")
        print(f"   File types processed:")
        for file_type, count in stats['file_types'].items():
            print(f"     {file_type}: {count} files")
        
        if stats['common_errors']:
            print(f"   Common issues:")
            for error, count in list(stats['common_errors'].items())[:3]:
                print(f"     {error}: {count} occurrences")
        
        # Clean up
        manager.cleanup()
        
        print(f"\n✅ Batch processing completed!")
        
    except KeyboardInterrupt:
        print("\n⏹️  Processing cancelled by user")
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())