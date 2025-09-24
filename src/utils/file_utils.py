"""File utility functions for the document processing pipeline."""

import os
import shutil
import hashlib
from pathlib import Path
from typing import List, Optional, Tuple, Union
import filetype


class FileUtils:
    """Utility class for file operations."""
    
    SUPPORTED_FORMATS = {
        'pdf': ['.pdf'],
        'image': ['.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp', '.gif', '.webp'],
        'document': ['.docx', '.doc', '.pptx', '.ppt', '.xlsx', '.xls'],
        'text': ['.txt', '.md', '.markdown', '.rtf']
    }
    
    @staticmethod
    def get_file_type(file_path: Union[str, Path]) -> Optional[str]:
        """
        Get the file type using python-filetype library.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File type string or None if cannot be determined
        """
        try:
            kind = filetype.guess(str(file_path))
            return kind.mime if kind else None
        except Exception:
            return None
    
    @staticmethod
    def is_supported_format(file_path: Union[str, Path], format_type: str = None) -> bool:
        """
        Check if file format is supported.
        
        Args:
            file_path: Path to the file
            format_type: Specific format type to check ('pdf', 'image', etc.)
                        If None, checks all supported formats
            
        Returns:
            True if format is supported
        """
        path = Path(file_path)
        ext = path.suffix.lower()
        
        if format_type:
            return ext in FileUtils.SUPPORTED_FORMATS.get(format_type, [])
        
        # Check all formats
        for formats in FileUtils.SUPPORTED_FORMATS.values():
            if ext in formats:
                return True
        return False
    
    @staticmethod
    def get_file_size(file_path: Union[str, Path]) -> int:
        """
        Get file size in bytes.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File size in bytes
        """
        return Path(file_path).stat().st_size
    
    @staticmethod
    def get_file_size_mb(file_path: Union[str, Path]) -> float:
        """
        Get file size in MB.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File size in MB
        """
        return FileUtils.get_file_size(file_path) / (1024 * 1024)
    
    @staticmethod
    def calculate_file_hash(file_path: Union[str, Path], algorithm: str = 'sha256') -> str:
        """
        Calculate file hash.
        
        Args:
            file_path: Path to the file
            algorithm: Hash algorithm ('md5', 'sha1', 'sha256')
            
        Returns:
            File hash string
        """
        hash_algo = hashlib.new(algorithm)
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_algo.update(chunk)
        
        return hash_algo.hexdigest()
    
    @staticmethod
    def create_backup(file_path: Union[str, Path], backup_dir: Optional[Union[str, Path]] = None) -> Path:
        """
        Create a backup of a file.
        
        Args:
            file_path: Path to the file to backup
            backup_dir: Directory to store backup (if None, uses same directory)
            
        Returns:
            Path to the backup file
        """
        path = Path(file_path)
        
        if backup_dir:
            backup_path = Path(backup_dir) / f"{path.stem}.backup{path.suffix}"
        else:
            backup_path = path.parent / f"{path.stem}.backup{path.suffix}"
        
        # Ensure backup directory exists
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.copy2(file_path, backup_path)
        return backup_path
    
    @staticmethod
    def clean_filename(filename: str, replacement: str = "_") -> str:
        """
        Clean filename by removing or replacing invalid characters.
        
        Args:
            filename: Original filename
            replacement: Character to replace invalid characters with
            
        Returns:
            Cleaned filename
        """
        # Windows invalid characters
        invalid_chars = '<>:"/\\|?*'
        
        cleaned = filename
        for char in invalid_chars:
            cleaned = cleaned.replace(char, replacement)
        
        # Remove multiple consecutive replacement characters
        while replacement + replacement in cleaned:
            cleaned = cleaned.replace(replacement + replacement, replacement)
        
        # Trim replacement characters from start and end
        cleaned = cleaned.strip(replacement)
        
        return cleaned
    
    @staticmethod
    def ensure_directory(directory: Union[str, Path]) -> Path:
        """
        Ensure directory exists, create if it doesn't.
        
        Args:
            directory: Directory path
            
        Returns:
            Path object for the directory
        """
        dir_path = Path(directory)
        dir_path.mkdir(parents=True, exist_ok=True)
        return dir_path
    
    @staticmethod
    def find_files(directory: Union[str, Path], 
                  patterns: List[str] = None,
                  recursive: bool = True,
                  max_size_mb: Optional[float] = None) -> List[Path]:
        """
        Find files in directory matching patterns.
        
        Args:
            directory: Directory to search
            patterns: List of file patterns (e.g., ['*.pdf', '*.png'])
            recursive: Whether to search recursively
            max_size_mb: Maximum file size in MB
            
        Returns:
            List of matching file paths
        """
        dir_path = Path(directory)
        files = []
        
        if not dir_path.exists():
            return files
        
        # Default patterns for supported formats
        if patterns is None:
            patterns = ['*.pdf', '*.png', '*.jpg', '*.jpeg', '*.tiff', '*.tif']
        
        for pattern in patterns:
            if recursive:
                found_files = dir_path.rglob(pattern)
            else:
                found_files = dir_path.glob(pattern)
            
            for file_path in found_files:
                if file_path.is_file():
                    # Check file size if limit specified
                    if max_size_mb and FileUtils.get_file_size_mb(file_path) > max_size_mb:
                        continue
                    files.append(file_path)
        
        return sorted(files)
    
    @staticmethod
    def move_file(src: Union[str, Path], dst: Union[str, Path], 
                 create_dirs: bool = True) -> Path:
        """
        Move file to destination.
        
        Args:
            src: Source file path
            dst: Destination file path
            create_dirs: Whether to create destination directories
            
        Returns:
            Path to moved file
        """
        src_path = Path(src)
        dst_path = Path(dst)
        
        if create_dirs:
            dst_path.parent.mkdir(parents=True, exist_ok=True)
        
        return shutil.move(str(src_path), str(dst_path))
    
    @staticmethod
    def copy_file(src: Union[str, Path], dst: Union[str, Path], 
                 create_dirs: bool = True) -> Path:
        """
        Copy file to destination.
        
        Args:
            src: Source file path
            dst: Destination file path
            create_dirs: Whether to create destination directories
            
        Returns:
            Path to copied file
        """
        src_path = Path(src)
        dst_path = Path(dst)
        
        if create_dirs:
            dst_path.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.copy2(str(src_path), str(dst_path))
        return dst_path
    
    @staticmethod
    def get_unique_filename(base_path: Union[str, Path]) -> Path:
        """
        Get a unique filename by adding a number suffix if file exists.
        
        Args:
            base_path: Base file path
            
        Returns:
            Unique file path
        """
        path = Path(base_path)
        
        if not path.exists():
            return path
        
        counter = 1
        stem = path.stem
        suffix = path.suffix
        parent = path.parent
        
        while True:
            new_name = f"{stem}_{counter}{suffix}"
            new_path = parent / new_name
            
            if not new_path.exists():
                return new_path
            
            counter += 1
    
    @staticmethod
    def clean_directory(directory: Union[str, Path], 
                       patterns: List[str] = None,
                       older_than_days: Optional[int] = None) -> int:
        """
        Clean directory by removing files matching patterns.
        
        Args:
            directory: Directory to clean
            patterns: File patterns to match (default: temp files)
            older_than_days: Only remove files older than this many days
            
        Returns:
            Number of files removed
        """
        dir_path = Path(directory)
        
        if not dir_path.exists():
            return 0
        
        if patterns is None:
            patterns = ['*.tmp', '*.temp', '*.log', '*~']
        
        removed_count = 0
        current_time = os.path.getctime if os.name == 'nt' else os.path.getmtime
        
        for pattern in patterns:
            for file_path in dir_path.glob(pattern):
                if file_path.is_file():
                    # Check age if specified
                    if older_than_days:
                        import time
                        file_age_days = (time.time() - current_time(file_path)) / 86400
                        if file_age_days < older_than_days:
                            continue
                    
                    try:
                        file_path.unlink()
                        removed_count += 1
                    except Exception:
                        pass  # Ignore errors when removing files
        
        return removed_count
    
    @staticmethod
    def get_file_info(file_path: Union[str, Path]) -> dict:
        """
        Get comprehensive file information.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dictionary with file information
        """
        path = Path(file_path)
        
        if not path.exists():
            return {}
        
        stat = path.stat()
        
        return {
            'name': path.name,
            'stem': path.stem,
            'suffix': path.suffix,
            'size_bytes': stat.st_size,
            'size_mb': stat.st_size / (1024 * 1024),
            'created': stat.st_ctime,
            'modified': stat.st_mtime,
            'is_file': path.is_file(),
            'is_dir': path.is_dir(),
            'parent': str(path.parent),
            'absolute_path': str(path.absolute()),
            'mime_type': FileUtils.get_file_type(path),
        }