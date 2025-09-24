"""Image utility functions for the document processing pipeline."""

import base64
import io
from pathlib import Path
from typing import List, Optional, Tuple, Union
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFont
import cv2


class ImageUtils:
    """Utility class for image operations."""
    
    @staticmethod
    def load_image(image_path: Union[str, Path]) -> Image.Image:
        """
        Load an image from file path.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            PIL Image object
        """
        return Image.open(image_path)
    
    @staticmethod
    def save_image(image: Image.Image, output_path: Union[str, Path], 
                  format: Optional[str] = None, quality: int = 95):
        """
        Save an image to file.
        
        Args:
            image: PIL Image object
            output_path: Path to save the image
            format: Image format (if None, inferred from extension)
            quality: JPEG quality (1-100)
        """
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        if format is None:
            format = path.suffix[1:].upper()
            if format == 'JPG':
                format = 'JPEG'
        
        save_kwargs = {}
        if format == 'JPEG':
            save_kwargs['quality'] = quality
            save_kwargs['optimize'] = True
        
        image.save(output_path, format=format, **save_kwargs)
    
    @staticmethod
    def resize_image(image: Image.Image, size: Tuple[int, int], 
                    maintain_aspect: bool = True) -> Image.Image:
        """
        Resize an image.
        
        Args:
            image: PIL Image object
            size: Target size (width, height)
            maintain_aspect: Whether to maintain aspect ratio
            
        Returns:
            Resized PIL Image object
        """
        if maintain_aspect:
            image.thumbnail(size, Image.Resampling.LANCZOS)
            return image
        else:
            return image.resize(size, Image.Resampling.LANCZOS)
    
    @staticmethod
    def create_thumbnail(image: Image.Image, size: Tuple[int, int] = (300, 400)) -> Image.Image:
        """
        Create a thumbnail of an image.
        
        Args:
            image: PIL Image object
            size: Thumbnail size (width, height)
            
        Returns:
            Thumbnail PIL Image object
        """
        thumbnail = image.copy()
        thumbnail.thumbnail(size, Image.Resampling.LANCZOS)
        return thumbnail
    
    @staticmethod
    def image_to_base64(image: Image.Image, format: str = 'PNG') -> str:
        """
        Convert PIL Image to base64 string.
        
        Args:
            image: PIL Image object
            format: Image format for encoding
            
        Returns:
            Base64 encoded string
        """
        buffer = io.BytesIO()
        image.save(buffer, format=format)
        return base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    @staticmethod
    def base64_to_image(base64_string: str) -> Image.Image:
        """
        Convert base64 string to PIL Image.
        
        Args:
            base64_string: Base64 encoded image string
            
        Returns:
            PIL Image object
        """
        image_data = base64.b64decode(base64_string)
        return Image.open(io.BytesIO(image_data))
    
    @staticmethod
    def crop_image(image: Image.Image, bbox: Tuple[int, int, int, int]) -> Image.Image:
        """
        Crop an image using bounding box.
        
        Args:
            image: PIL Image object
            bbox: Bounding box (left, top, right, bottom)
            
        Returns:
            Cropped PIL Image object
        """
        return image.crop(bbox)
    
    @staticmethod
    def add_border(image: Image.Image, border_width: int = 10, 
                  border_color: str = 'white') -> Image.Image:
        """
        Add border to an image.
        
        Args:
            image: PIL Image object
            border_width: Width of border in pixels
            border_color: Color of border
            
        Returns:
            Image with border
        """
        return ImageOps.expand(image, border=border_width, fill=border_color)
    
    @staticmethod
    def rotate_image(image: Image.Image, angle: float, 
                    expand: bool = True, fillcolor: str = 'white') -> Image.Image:
        """
        Rotate an image.
        
        Args:
            image: PIL Image object
            angle: Rotation angle in degrees
            expand: Whether to expand image to fit rotated content
            fillcolor: Fill color for empty areas
            
        Returns:
            Rotated PIL Image object
        """
        return image.rotate(angle, expand=expand, fillcolor=fillcolor)
    
    @staticmethod
    def enhance_contrast(image: Image.Image, factor: float = 1.2) -> Image.Image:
        """
        Enhance image contrast.
        
        Args:
            image: PIL Image object
            factor: Contrast enhancement factor (1.0 = no change)
            
        Returns:
            Enhanced PIL Image object
        """
        from PIL import ImageEnhance
        enhancer = ImageEnhance.Contrast(image)
        return enhancer.enhance(factor)
    
    @staticmethod
    def enhance_sharpness(image: Image.Image, factor: float = 1.2) -> Image.Image:
        """
        Enhance image sharpness.
        
        Args:
            image: PIL Image object
            factor: Sharpness enhancement factor (1.0 = no change)
            
        Returns:
            Enhanced PIL Image object
        """
        from PIL import ImageEnhance
        enhancer = ImageEnhance.Sharpness(image)
        return enhancer.enhance(factor)
    
    @staticmethod
    def convert_to_grayscale(image: Image.Image) -> Image.Image:
        """
        Convert image to grayscale.
        
        Args:
            image: PIL Image object
            
        Returns:
            Grayscale PIL Image object
        """
        return image.convert('L')
    
    @staticmethod
    def normalize_image_for_ocr(image: Image.Image) -> Image.Image:
        """
        Normalize image for better OCR results.
        
        Args:
            image: PIL Image object
            
        Returns:
            Normalized PIL Image object
        """
        # Convert to grayscale
        if image.mode != 'L':
            image = ImageUtils.convert_to_grayscale(image)
        
        # Enhance contrast
        image = ImageUtils.enhance_contrast(image, factor=1.2)
        
        # Enhance sharpness
        image = ImageUtils.enhance_sharpness(image, factor=1.1)
        
        return image
    
    @staticmethod
    def detect_text_regions(image: Image.Image) -> List[Tuple[int, int, int, int]]:
        """
        Detect text regions in an image using OpenCV.
        
        Args:
            image: PIL Image object
            
        Returns:
            List of bounding boxes (x, y, width, height)
        """
        # Convert PIL to OpenCV
        img_array = np.array(image)
        if len(img_array.shape) == 3:
            img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        else:
            img_cv = img_array
        
        # Convert to grayscale if needed
        if len(img_cv.shape) == 3:
            gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        else:
            gray = img_cv
        
        # Apply threshold to get binary image
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter contours and get bounding boxes
        text_regions = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            # Filter small regions
            if w > 20 and h > 10:
                text_regions.append((x, y, w, h))
        
        return text_regions
    
    @staticmethod
    def create_comparison_image(image1: Image.Image, image2: Image.Image, 
                              title1: str = "Original", title2: str = "Processed") -> Image.Image:
        """
        Create a side-by-side comparison image.
        
        Args:
            image1: First PIL Image object
            image2: Second PIL Image object
            title1: Title for first image
            title2: Title for second image
            
        Returns:
            Combined comparison PIL Image object
        """
        # Resize images to same height
        max_height = max(image1.height, image2.height)
        
        # Resize maintaining aspect ratio
        img1_resized = ImageUtils.resize_image(image1.copy(), (image1.width, max_height))
        img2_resized = ImageUtils.resize_image(image2.copy(), (image2.width, max_height))
        
        # Create new image with combined width
        total_width = img1_resized.width + img2_resized.width + 20  # 20px gap
        combined = Image.new('RGB', (total_width, max_height + 50), 'white')
        
        # Paste images
        combined.paste(img1_resized, (10, 40))
        combined.paste(img2_resized, (img1_resized.width + 20, 40))
        
        # Add titles
        draw = ImageDraw.Draw(combined)
        try:
            # Try to use a nice font
            font = ImageFont.truetype("arial.ttf", 16)
        except:
            # Fallback to default font
            font = ImageFont.load_default()
        
        # Draw titles
        draw.text((10, 10), title1, fill='black', font=font)
        draw.text((img1_resized.width + 20, 10), title2, fill='black', font=font)
        
        return combined
    
    @staticmethod
    def get_image_stats(image: Image.Image) -> dict:
        """
        Get image statistics.
        
        Args:
            image: PIL Image object
            
        Returns:
            Dictionary with image statistics
        """
        img_array = np.array(image)
        
        stats = {
            'width': image.width,
            'height': image.height,
            'mode': image.mode,
            'format': image.format,
            'has_transparency': image.mode in ('RGBA', 'LA') or 'transparency' in image.info,
        }
        
        # Add channel statistics if image has numerical data
        if img_array.dtype in [np.uint8, np.uint16, np.float32, np.float64]:
            if len(img_array.shape) == 2:  # Grayscale
                stats.update({
                    'mean_intensity': float(np.mean(img_array)),
                    'std_intensity': float(np.std(img_array)),
                    'min_intensity': float(np.min(img_array)),
                    'max_intensity': float(np.max(img_array)),
                })
            elif len(img_array.shape) == 3:  # Color
                stats.update({
                    'mean_intensity': [float(np.mean(img_array[:, :, i])) for i in range(img_array.shape[2])],
                    'std_intensity': [float(np.std(img_array[:, :, i])) for i in range(img_array.shape[2])],
                })
        
        return stats
    
    @staticmethod
    def create_grid(images: List[Image.Image], cols: int = 3, 
                   spacing: int = 10, background: str = 'white') -> Image.Image:
        """
        Create a grid layout of images.
        
        Args:
            images: List of PIL Image objects
            cols: Number of columns in grid
            spacing: Spacing between images
            background: Background color
            
        Returns:
            Grid layout PIL Image object
        """
        if not images:
            return Image.new('RGB', (100, 100), background)
        
        # Calculate grid dimensions
        rows = (len(images) + cols - 1) // cols
        
        # Find maximum dimensions
        max_width = max(img.width for img in images)
        max_height = max(img.height for img in images)
        
        # Calculate total dimensions
        total_width = cols * max_width + (cols + 1) * spacing
        total_height = rows * max_height + (rows + 1) * spacing
        
        # Create grid image
        grid = Image.new('RGB', (total_width, total_height), background)
        
        # Place images
        for i, img in enumerate(images):
            row = i // cols
            col = i % cols
            
            x = col * (max_width + spacing) + spacing
            y = row * (max_height + spacing) + spacing
            
            # Center image in cell
            x_offset = (max_width - img.width) // 2
            y_offset = (max_height - img.height) // 2
            
            grid.paste(img, (x + x_offset, y + y_offset))
        
        return grid
    
    @staticmethod
    def extract_dominant_colors(image: Image.Image, num_colors: int = 5) -> List[Tuple[int, int, int]]:
        """
        Extract dominant colors from an image.
        
        Args:
            image: PIL Image object
            num_colors: Number of dominant colors to extract
            
        Returns:
            List of RGB tuples
        """
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize for faster processing
        image = image.resize((150, 150))
        
        # Convert to numpy array
        img_array = np.array(image)
        
        # Reshape to list of pixels
        pixels = img_array.reshape(-1, 3)
        
        # Use k-means clustering to find dominant colors
        from sklearn.cluster import KMeans
        
        kmeans = KMeans(n_clusters=num_colors, random_state=42)
        kmeans.fit(pixels)
        
        # Get cluster centers (dominant colors)
        colors = kmeans.cluster_centers_.astype(int)
        
        return [tuple(color) for color in colors]