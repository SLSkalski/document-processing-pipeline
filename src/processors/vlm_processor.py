"""VLM processor using SmolVLM for automated image descriptions."""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import torch
from PIL import Image
from transformers import AutoProcessor, AutoModelForVision2Seq
import warnings

from .base_processor import BaseProcessor, ProcessingResult
from ..utils import ImageUtils

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore")


class VLMProcessor(BaseProcessor):
    """Processor for generating image descriptions using SmolVLM."""
    
    def __init__(self, config: Dict[str, Any] = None, logger=None):
        """
        Initialize VLM processor.
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        super().__init__(config, logger)
        self.model = None
        self.processor = None
        self.device = None
    
    def initialize(self) -> bool:
        """
        Initialize the SmolVLM model.
        
        Returns:
            True if initialization successful
        """
        try:
            self.log_info("Initializing SmolVLM processor...")
            
            # Determine device
            device_config = self.config.get('device', 'auto')
            if device_config == 'auto':
                self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            else:
                self.device = device_config
            
            self.log_info(f"Using device: {self.device}")
            
            # Get model name
            model_name = self.config.get('model_name', 'HuggingFaceTB/SmolVLM-Instruct')
            cache_dir = self.config.get('cache_dir', './models')
            
            # Ensure cache directory exists
            Path(cache_dir).mkdir(parents=True, exist_ok=True)
            
            # Load processor
            self.log_info("Loading processor...")
            self.processor = AutoProcessor.from_pretrained(
                model_name,
                cache_dir=cache_dir,
                trust_remote_code=True
            )
            
            # Load model
            self.log_info("Loading model...")
            self.model = AutoModelForVision2Seq.from_pretrained(
                model_name,
                cache_dir=cache_dir,
                torch_dtype=torch.float16 if self.device == 'cuda' else torch.float32,
                trust_remote_code=True
            )
            
            # Move model to device
            self.model = self.model.to(self.device)
            self.model.eval()  # Set to evaluation mode
            
            self._initialized = True
            self.log_success(f"SmolVLM processor initialized successfully on {self.device}")
            return True
            
        except Exception as e:
            self.log_error(f"Failed to initialize SmolVLM processor: {e}")
            return False
    
    def process(self, input_path: Union[str, Path], **kwargs) -> ProcessingResult:
        """
        Process an image to generate description.
        
        Args:
            input_path: Path to input image
            **kwargs: Additional processing parameters
                - prompt: Custom prompt for image description
                - max_length: Maximum length of generated text
                - temperature: Sampling temperature
                - num_beams: Number of beams for beam search
            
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
            self.log_info(f"Generating description for: {input_path.name}")
            
            # Load image
            image = ImageUtils.load_image(input_path)
            
            # Generate description
            description = self._generate_description(image, **kwargs)
            
            if description:
                result.content = description
                
                # Add image information
                image_stats = ImageUtils.get_image_stats(image)
                result.update_metadata(
                    image_stats=image_stats,
                    vlm_model=self.config.get('model_name', 'SmolVLM'),
                    description_length=len(description.split()),
                )
                
                # Add generated image data
                result.add_image({
                    'type': 'processed',
                    'source_path': str(input_path),
                    'description': description,
                    'stats': image_stats
                })
                
                self.log_success(f"Generated description: {input_path.name}")
            else:
                result.add_error("Failed to generate description")
                
        except Exception as e:
            self.log_error(f"Error processing image {input_path}: {e}")
            result.add_error(str(e))
        
        result.processing_time = time.time() - start_time
        return result
    
    def process_multiple_images(self, images: List[Image.Image], 
                              prompts: Optional[List[str]] = None) -> List[str]:
        """
        Process multiple images to generate descriptions.
        
        Args:
            images: List of PIL Image objects
            prompts: Optional list of custom prompts (one per image)
            
        Returns:
            List of generated descriptions
        """
        if not self.is_initialized():
            if not self.initialize():
                return []
        
        descriptions = []
        prompts = prompts or [None] * len(images)
        
        for i, (image, prompt) in enumerate(zip(images, prompts)):
            try:
                self.log_info(f"Processing image {i+1}/{len(images)}")
                description = self._generate_description(image, prompt=prompt)
                descriptions.append(description or "")
            except Exception as e:
                self.log_warning(f"Failed to process image {i+1}: {e}")
                descriptions.append("")
        
        return descriptions
    
    def _generate_description(self, image: Image.Image, **kwargs) -> Optional[str]:
        """
        Generate description for a single image.
        
        Args:
            image: PIL Image object
            **kwargs: Generation parameters
            
        Returns:
            Generated description or None
        """
        try:
            # Get generation parameters
            prompt = kwargs.get('prompt', "Describe this image in detail.")
            max_length = kwargs.get('max_length', self.config.get('max_length', 512))
            temperature = kwargs.get('temperature', self.config.get('temperature', 0.3))
            num_beams = kwargs.get('num_beams', 3)
            
            # Prepare inputs
            messages = [
                {
                    "role": "user", 
                    "content": [
                        {"type": "image", "image": image},
                        {"type": "text", "text": prompt}
                    ]
                }
            ]
            
            # Apply chat template and process
            formatted_prompt = self.processor.apply_chat_template(
                messages, 
                add_generation_prompt=True
            )
            
            inputs = self.processor(
                text=formatted_prompt,
                images=[image],
                return_tensors="pt"
            )
            
            # Move inputs to device
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate with no_grad for efficiency
            with torch.no_grad():
                generated_ids = self.model.generate(
                    **inputs,
                    max_new_tokens=max_length,
                    temperature=temperature,
                    num_beams=num_beams,
                    do_sample=temperature > 0,
                    pad_token_id=self.processor.tokenizer.pad_token_id,
                    eos_token_id=self.processor.tokenizer.eos_token_id,
                )
            
            # Decode generated text
            generated_text = self.processor.decode(
                generated_ids[0], 
                skip_special_tokens=True
            )
            
            # Extract the generated part (remove the prompt)
            # SmolVLM typically includes the input in the output
            if "Assistant:" in generated_text:
                description = generated_text.split("Assistant:")[-1].strip()
            else:
                # Fallback: take everything after the prompt
                description = generated_text[len(formatted_prompt):].strip()
            
            return description if description else None
            
        except Exception as e:
            self.log_error(f"Error generating description: {e}")
            return None
    
    def generate_batch_descriptions(self, images: List[Image.Image], 
                                  batch_size: Optional[int] = None) -> List[str]:
        """
        Generate descriptions for multiple images in batches.
        
        Args:
            images: List of PIL Image objects
            batch_size: Batch size (if None, uses config or 1)
            
        Returns:
            List of generated descriptions
        """
        if not self.is_initialized():
            if not self.initialize():
                return [""] * len(images)
        
        batch_size = batch_size or self.config.get('batch_size', 1)
        descriptions = []
        
        # Process in batches
        for i in range(0, len(images), batch_size):
            batch = images[i:i + batch_size]
            self.log_info(f"Processing batch {i//batch_size + 1}/{(len(images) + batch_size - 1)//batch_size}")
            
            try:
                batch_descriptions = self.process_multiple_images(batch)
                descriptions.extend(batch_descriptions)
            except Exception as e:
                self.log_error(f"Error processing batch: {e}")
                descriptions.extend([""] * len(batch))
        
        return descriptions
    
    def describe_document_images(self, images: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate descriptions for document images with context.
        
        Args:
            images: List of image data dictionaries from document processing
            
        Returns:
            List of enhanced image data with descriptions
        """
        enhanced_images = []
        
        for i, image_data in enumerate(images):
            try:
                enhanced_data = image_data.copy()
                
                # Get image from base64 or other format
                image = None
                if 'base64' in image_data:
                    image = ImageUtils.base64_to_image(image_data['base64'])
                elif 'image_content' in image_data:
                    image = image_data['image_content']
                
                if image:
                    # Generate contextual description
                    context = self._get_image_context(image_data)
                    prompt = f"This is an image from a document. {context} Describe what you see in this image."
                    
                    description = self._generate_description(image, prompt=prompt)
                    
                    if description:
                        enhanced_data['description'] = description
                        enhanced_data['ai_generated'] = True
                        enhanced_data['description_model'] = self.config.get('model_name', 'SmolVLM')
                    else:
                        enhanced_data['description'] = "Unable to generate description"
                        enhanced_data['ai_generated'] = False
                
                enhanced_images.append(enhanced_data)
                
            except Exception as e:
                self.log_warning(f"Failed to process image {i}: {e}")
                enhanced_images.append(image_data)  # Return original data
        
        return enhanced_images
    
    def _get_image_context(self, image_data: Dict[str, Any]) -> str:
        """
        Generate context description for document image.
        
        Args:
            image_data: Image data dictionary
            
        Returns:
            Context string
        """
        context_parts = []
        
        if 'source_page' in image_data and image_data['source_page']:
            context_parts.append(f"It appears on page {image_data['source_page']}")
        
        if 'type' in image_data:
            if image_data['type'] == 'table':
                context_parts.append("It appears to be a table or structured data")
            elif image_data['type'] == 'figure':
                context_parts.append("It appears to be a figure or diagram")
        
        if 'caption' in image_data and image_data['caption']:
            context_parts.append(f"It has the caption: '{image_data['caption']}'")
        
        return ". ".join(context_parts) + "." if context_parts else ""
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats."""
        return ['.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp', '.webp']
    
    def cleanup(self):
        """Clean up processor resources."""
        if self.model:
            del self.model
            self.model = None
        
        if self.processor:
            del self.processor
            self.processor = None
        
        # Clear GPU cache if using CUDA
        if self.device == 'cuda' and torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        self._initialized = False
        self.log_info("VLM processor cleaned up")