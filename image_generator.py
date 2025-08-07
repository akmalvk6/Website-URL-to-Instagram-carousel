import openai
import requests
from typing import Dict, List
import os
from PIL import Image
import time
from config import OPENAI_API_KEY, IMAGE_WIDTH, IMAGE_HEIGHT, IMAGES_DIR


class ImageGenerator:
    """Generate AI images using DALL-E API based on text prompts."""
    
    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY in your environment.")
        openai.api_key = OPENAI_API_KEY
        
        # Ensure output directory exists
        os.makedirs(IMAGES_DIR, exist_ok=True)
    
    def generate_images(self, prompts: Dict[str, str]) -> Dict[str, str]:
        """Generate images for all prompts and return local file paths."""
        
        image_paths = {}
        
        print(f"🎨 Generating {len(prompts)} images...")
        
        for slide_key, prompt in prompts.items():
            try:
                print(f"Generating image for {slide_key}...")
                image_path = self._generate_single_image(prompt, slide_key)
                image_paths[slide_key] = image_path
                
                # Small delay to respect rate limits
                time.sleep(1)
                
            except Exception as e:
                print(f"Failed to generate image for {slide_key}: {str(e)}")
                # Generate fallback image
                image_paths[slide_key] = self._create_fallback_image(slide_key)
        
        return image_paths
    
    def _generate_single_image(self, prompt: str, slide_key: str) -> str:
        """Generate a single image from a prompt."""
        
        try:
            # Call DALL-E API
            response = openai.Image.create(
                prompt=prompt,
                n=1,
                size="1024x1024",  # DALL-E's available size
                response_format="url"
            )
            
            # Get the image URL
            image_url = response['data'][0]['url']
            
            # Download and save the image
            image_path = self._download_and_resize_image(image_url, slide_key)
            
            return image_path
            
        except Exception as e:
            raise Exception(f"DALL-E API failed: {str(e)}")
    
    def _download_and_resize_image(self, image_url: str, slide_key: str) -> str:
        """Download image from URL and resize to Instagram dimensions."""
        
        try:
            # Download the image
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            
            # Save temporary file
            temp_path = os.path.join(IMAGES_DIR, f"temp_{slide_key}.png")
            with open(temp_path, 'wb') as f:
                f.write(response.content)
            
            # Open and resize image
            with Image.open(temp_path) as img:
                # Convert to RGB if needed
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Resize to Instagram portrait dimensions (1080x1350)
                resized_img = self._resize_to_instagram_format(img)
                
                # Save final image
                final_path = os.path.join(IMAGES_DIR, f"{slide_key}.png")
                resized_img.save(final_path, 'PNG', quality=95)
            
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            return final_path
            
        except Exception as e:
            raise Exception(f"Failed to download/resize image: {str(e)}")
    
    def _resize_to_instagram_format(self, img: Image.Image) -> Image.Image:
        """Resize image to Instagram portrait format (1080x1350) maintaining aspect ratio."""
        
        target_width, target_height = IMAGE_WIDTH, IMAGE_HEIGHT
        img_width, img_height = img.size
        
        # Calculate scaling to fit the target dimensions
        scale_width = target_width / img_width
        scale_height = target_height / img_height
        scale = max(scale_width, scale_height)  # Scale to fill
        
        # Calculate new dimensions
        new_width = int(img_width * scale)
        new_height = int(img_height * scale)
        
        # Resize the image
        resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Create a new image with target dimensions
        final_img = Image.new('RGB', (target_width, target_height), (255, 255, 255))
        
        # Calculate position to center the image
        x_offset = (target_width - new_width) // 2
        y_offset = (target_height - new_height) // 2
        
        # Paste the resized image onto the final image
        final_img.paste(resized_img, (x_offset, y_offset))
        
        return final_img
    
    def _create_fallback_image(self, slide_key: str) -> str:
        """Create a simple fallback image if AI generation fails."""
        
        try:
            # Create a simple gradient background
            img = Image.new('RGB', (IMAGE_WIDTH, IMAGE_HEIGHT), (240, 240, 240))
            
            # Add some basic visual elements
            from PIL import ImageDraw
            draw = ImageDraw.Draw(img)
            
            # Create a simple gradient effect
            for y in range(IMAGE_HEIGHT):
                color_intensity = int(240 - (y / IMAGE_HEIGHT) * 40)
                draw.line([(0, y), (IMAGE_WIDTH, y)], fill=(color_intensity, color_intensity + 10, color_intensity + 20))
            
            # Save the image
            fallback_path = os.path.join(IMAGES_DIR, f"{slide_key}_fallback.png")
            img.save(fallback_path, 'PNG')
            
            return fallback_path
            
        except Exception as e:
            # If even fallback fails, return empty string
            print(f"Failed to create fallback image: {str(e)}")
            return ""
    
    def validate_api_key(self) -> bool:
        """Validate that the OpenAI API key is working."""
        try:
            # Make a simple API call to test the key
            openai.Model.list()
            return True
        except Exception as e:
            print(f"OpenAI API key validation failed: {str(e)}")
            return False