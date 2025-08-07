import requests
from typing import Dict, List
import os
from PIL import Image
import time
from config import IMAGE_WIDTH, IMAGE_HEIGHT, IMAGES_DIR
from llm_client import LLMClient


class ImageGenerator:
    """Generate AI images using DALL-E API based on text prompts."""
    
    def __init__(self):
        self.llm_client = LLMClient()
        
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
            # Generate image using the selected provider
            image_result = self.llm_client.generate_image(prompt)
            
            # Handle different return types
            if image_result is None:
                # Image generation failed, use fallback
                return self._create_fallback_image(slide_key)
            elif isinstance(image_result, str) and image_result.startswith('http'):
                # OpenAI returns URL
                image_url = image_result
            else:
                # Hugging Face returns base64 data
                image_path = self._save_base64_image(image_result, slide_key)
                return image_path
            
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
        """Create a beautiful fallback image if AI generation fails."""
        
        try:
            from PIL import ImageDraw
            import random
            
            # Create a modern gradient background
            img = Image.new('RGB', (IMAGE_WIDTH, IMAGE_HEIGHT), (255, 255, 255))
            draw = ImageDraw.Draw(img)
            
            # Create different modern gradients based on slide type
            if 'hero' in slide_key:
                # Hero slide - dramatic blue to purple gradient
                for y in range(IMAGE_HEIGHT):
                    progress = y / IMAGE_HEIGHT
                    r = int(50 + progress * 150)
                    g = int(100 + progress * 80)
                    b = int(200 + progress * 55)
                    draw.line([(0, y), (IMAGE_WIDTH, y)], fill=(r, g, b))
                
                # Add modern geometric elements for hero
                for i in range(5):
                    x = random.randint(100, IMAGE_WIDTH - 100)
                    y = random.randint(100, IMAGE_HEIGHT - 100)
                    size = random.randint(20, 60)
                    opacity = random.randint(30, 80)
                    draw.ellipse([x-size, y-size, x+size, y+size], 
                               fill=(255, 255, 255, opacity))
                    
            elif 'cta' in slide_key:
                # CTA slide - warm orange to red gradient
                for y in range(IMAGE_HEIGHT):
                    progress = y / IMAGE_HEIGHT
                    r = int(255 - progress * 50)
                    g = int(180 - progress * 100)
                    b = int(120 - progress * 50)
                    draw.line([(0, y), (IMAGE_WIDTH, y)], fill=(r, g, b))
                
                # Add engagement elements for CTA
                for i in range(3):
                    x = random.randint(150, IMAGE_WIDTH - 150)
                    y = random.randint(200, IMAGE_HEIGHT - 200)
                    size = random.randint(30, 80)
                    draw.rectangle([x-size, y-size, x+size, y+size], 
                                 fill=(255, 255, 255, 40), outline=(255, 255, 255, 120))
                    
            else:
                # Content slides - professional gradients with variety
                gradients = [
                    # Blue to teal
                    lambda y: (int(100 + (y/IMAGE_HEIGHT)*80), int(150 + (y/IMAGE_HEIGHT)*60), int(200 + (y/IMAGE_HEIGHT)*55)),
                    # Purple to pink
                    lambda y: (int(150 + (y/IMAGE_HEIGHT)*50), int(100 + (y/IMAGE_HEIGHT)*80), int(200 + (y/IMAGE_HEIGHT)*55)),
                    # Green to blue
                    lambda y: (int(120 + (y/IMAGE_HEIGHT)*60), int(180 + (y/IMAGE_HEIGHT)*40), int(150 + (y/IMAGE_HEIGHT)*100)),
                    # Orange to red
                    lambda y: (int(220 + (y/IMAGE_HEIGHT)*35), int(150 + (y/IMAGE_HEIGHT)*50), int(100 + (y/IMAGE_HEIGHT)*80))
                ]
                
                # Choose gradient based on slide number
                slide_num = int(slide_key.split('_')[1]) if '_' in slide_key else 2
                gradient_func = gradients[(slide_num - 2) % len(gradients)]
                
                for y in range(IMAGE_HEIGHT):
                    r, g, b = gradient_func(y)
                    draw.line([(0, y), (IMAGE_WIDTH, y)], fill=(r, g, b))
                
                # Add subtle geometric elements
                for i in range(2):
                    x = random.randint(100, IMAGE_WIDTH - 100)
                    y = random.randint(150, IMAGE_HEIGHT - 150)
                    size = random.randint(25, 45)
                    draw.ellipse([x-size, y-size, x+size, y+size], 
                               fill=(255, 255, 255, 20), outline=(255, 255, 255, 60))
            
            # Save the image
            fallback_path = os.path.join(IMAGES_DIR, f"{slide_key}.png")
            img.save(fallback_path, 'PNG', quality=95)
            
            return fallback_path
            
        except Exception as e:
            # If even fallback fails, return empty string
            print(f"Failed to create fallback image: {str(e)}")
            return ""
    
    def _save_base64_image(self, image_data: bytes, slide_key: str) -> str:
        """Save base64 image data to file."""
        try:
            # Save the image data directly
            image_path = os.path.join(IMAGES_DIR, f"{slide_key}.png")
            with open(image_path, 'wb') as f:
                f.write(image_data)
            
            # Open and resize image
            with Image.open(image_path) as img:
                # Convert to RGB if needed
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Resize to Instagram portrait dimensions (1080x1350)
                resized_img = self._resize_to_instagram_format(img)
                
                # Save final image
                resized_img.save(image_path, 'PNG', quality=95)
            
            return image_path
            
        except Exception as e:
            raise Exception(f"Failed to save base64 image: {str(e)}")
    
    def validate_api_key(self) -> bool:
        """Validate that the API key is working."""
        try:
            # Test with a simple prompt
            test_result = self.llm_client.generate_image("test")
            return True
        except Exception as e:
            print(f"API key validation failed: {str(e)}")
            return False