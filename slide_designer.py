from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
from typing import Dict, List, Tuple, Optional
import os
import textwrap
from config import IMAGE_WIDTH, IMAGE_HEIGHT, FONT_SIZES, COLORS, SLIDES_DIR


class SlideDesigner:
    """Design Instagram carousel slides by combining images with text overlays."""
    
    def __init__(self):
        # Ensure output directory exists
        os.makedirs(SLIDES_DIR, exist_ok=True)
        
        # Try to load fonts (fallback to default if not available)
        self.fonts = self._load_fonts()
    
    def create_slides(self, 
                     bullet_points: List[Dict[str, str]], 
                     image_paths: Dict[str, str], 
                     title: str) -> Dict[str, str]:
        """Create all carousel slides combining images with text."""
        
        slide_paths = {}
        
        print(f"🎨 Creating {len(image_paths)} carousel slides...")
        
        # Create hero slide
        if 'hero' in image_paths:
            hero_path = self._create_hero_slide(title, image_paths['hero'])
            slide_paths['slide_1'] = hero_path
        
        # Create content slides
        for i, bullet in enumerate(bullet_points):
            slide_key = f'slide_{i+2}'
            if slide_key in image_paths:
                slide_path = self._create_content_slide(bullet, image_paths[slide_key], i+2)
                slide_paths[slide_key] = slide_path
        
        # Create CTA slide
        cta_slide_key = f'slide_{len(bullet_points)+2}'
        if cta_slide_key in image_paths:
            cta_path = self._create_cta_slide(image_paths[cta_slide_key])
            slide_paths[cta_slide_key] = cta_path
        
        return slide_paths
    
    def _create_hero_slide(self, title: str, image_path: str) -> str:
        """Create the hero slide with title overlay."""
        
        try:
            # Load and prepare background image
            bg_img = self._prepare_background_image(image_path)
            
            # Create overlay
            overlay = Image.new('RGBA', (IMAGE_WIDTH, IMAGE_HEIGHT), (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            
            # Add gradient background for text readability
            self._add_gradient_background(draw, 0, IMAGE_HEIGHT//3, IMAGE_WIDTH, IMAGE_HEIGHT//2, 
                                        (0, 0, 0, 160), (0, 0, 0, 100))
            
            # Add title text
            self._add_centered_text(
                draw, 
                title, 
                y_position=IMAGE_HEIGHT//2,
                font_size=FONT_SIZES['title'],
                color=COLORS['white'],
                max_width=IMAGE_WIDTH - 80
            )
            
            # Add subtitle
            self._add_centered_text(
                draw,
                "Swipe for key insights →",
                y_position=IMAGE_HEIGHT//2 + 120,
                font_size=FONT_SIZES['caption'],
                color=COLORS['white'],
                max_width=IMAGE_WIDTH - 80
            )
            
            # Combine background and overlay
            final_img = Image.alpha_composite(bg_img, overlay)
            
            # Save the slide
            output_path = os.path.join(SLIDES_DIR, "slide_1_hero.png")
            final_img.convert('RGB').save(output_path, 'PNG', quality=95)
            
            return output_path
            
        except Exception as e:
            print(f"Failed to create hero slide: {str(e)}")
            return self._create_text_only_slide(title, "Hero Slide")
    
    def _create_content_slide(self, bullet: Dict[str, str], image_path: str, slide_number: int) -> str:
        """Create a content slide with bullet point text overlay."""
        
        try:
            # Load and prepare background image
            bg_img = self._prepare_background_image(image_path)
            
            # Create overlay
            overlay = Image.new('RGBA', (IMAGE_WIDTH, IMAGE_HEIGHT), (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            
            # Calculate text area
            text_start_y = IMAGE_HEIGHT // 3
            text_height = IMAGE_HEIGHT // 2
            
            # Add gradient background for text readability
            self._add_gradient_background(draw, 0, text_start_y, IMAGE_WIDTH, text_height, 
                                        (0, 0, 0, 180), (0, 0, 0, 120))
            
            # Add headline with enhanced styling
            headline = bullet.get('headline', f'Point {slide_number - 1}')
            headline_y = text_start_y + 40
            
            self._add_centered_text(
                draw,
                headline,
                y_position=headline_y,
                font_size=FONT_SIZES['subtitle'] + 4,
                color=(255, 255, 255),
                max_width=IMAGE_WIDTH - 100,
                bold=True
            )
            
            # Add main text with better formatting
            main_text = bullet.get('text', '')
            text_y = headline_y + 100
            
            self._add_centered_text(
                draw,
                main_text,
                y_position=text_y,
                font_size=FONT_SIZES['body'] + 2,
                color=(255, 255, 255),
                max_width=IMAGE_WIDTH - 100
            )
            
            # Add hashtags if available
            hashtags = bullet.get('hashtags', [])
            if hashtags:
                hashtag_text = ' '.join([f"#{tag}" for tag in hashtags[:3]])
                hashtag_y = text_y + 80
                self._add_centered_text(
                    draw,
                    hashtag_text,
                    y_position=hashtag_y,
                    font_size=FONT_SIZES['caption'],
                    color=(200, 200, 200),
                    max_width=IMAGE_WIDTH - 80
                )
            
            # Add slide number indicator
            self._add_slide_indicator(draw, slide_number, len(bullet.get('hashtags', [])) + 2)
            
            # Combine background and overlay
            final_img = Image.alpha_composite(bg_img, overlay)
            
            # Save the slide
            output_path = os.path.join(SLIDES_DIR, f"slide_{slide_number}_content.png")
            final_img.convert('RGB').save(output_path, 'PNG', quality=95)
            
            return output_path
            
        except Exception as e:
            print(f"Failed to create content slide {slide_number}: {str(e)}")
            return self._create_text_only_slide(bullet.get('text', ''), f"Slide {slide_number}")
    
    def _create_cta_slide(self, image_path: str) -> str:
        """Create a call-to-action slide."""
        
        try:
            # Load and prepare background image
            bg_img = self._prepare_background_image(image_path)
            
            # Create overlay
            overlay = Image.new('RGBA', (IMAGE_WIDTH, IMAGE_HEIGHT), (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            
            # Add semi-transparent background
            self._add_text_background(draw, 0, IMAGE_HEIGHT//4, IMAGE_WIDTH, IMAGE_HEIGHT//2, (0, 0, 0, 120))
            
            # Add main CTA text
            self._add_centered_text(
                draw,
                "What's your take?",
                y_position=IMAGE_HEIGHT//2 - 50,
                font_size=FONT_SIZES['title'],
                color=COLORS['white'],
                max_width=IMAGE_WIDTH - 80,
                bold=True
            )
            
            # Add secondary text
            self._add_centered_text(
                draw,
                "Drop a comment below 👇",
                y_position=IMAGE_HEIGHT//2 + 40,
                font_size=FONT_SIZES['subtitle'],
                color=COLORS['white'],
                max_width=IMAGE_WIDTH - 80
            )
            
            # Add engagement prompt
            self._add_centered_text(
                draw,
                "Follow for more insights",
                y_position=IMAGE_HEIGHT//2 + 120,
                font_size=FONT_SIZES['body'],
                color=COLORS['white'],
                max_width=IMAGE_WIDTH - 80
            )
            
            # Combine background and overlay
            final_img = Image.alpha_composite(bg_img, overlay)
            
            # Save the slide
            output_path = os.path.join(SLIDES_DIR, "slide_cta.png")
            final_img.convert('RGB').save(output_path, 'PNG', quality=95)
            
            return output_path
            
        except Exception as e:
            print(f"Failed to create CTA slide: {str(e)}")
            return self._create_text_only_slide("What's your take?\nDrop a comment below 👇", "CTA Slide")
    
    def _prepare_background_image(self, image_path: str) -> Image.Image:
        """Prepare background image with proper formatting."""
        
        if not image_path or not os.path.exists(image_path):
            # Create a default background
            img = Image.new('RGBA', (IMAGE_WIDTH, IMAGE_HEIGHT), (240, 240, 240, 255))
        else:
            img = Image.open(image_path)
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
        
        # Ensure correct dimensions
        if img.size != (IMAGE_WIDTH, IMAGE_HEIGHT):
            img = img.resize((IMAGE_WIDTH, IMAGE_HEIGHT), Image.Resampling.LANCZOS)
        
        # Apply slight darkening for better text contrast
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(0.8)
        
        return img
    
    def _add_text_background(self, draw: ImageDraw.Draw, x: int, y: int, width: int, height: int, color: Tuple[int, int, int, int]):
        """Add a semi-transparent background rectangle for text."""
        draw.rectangle([x, y, x + width, y + height], fill=color)
    
    def _add_gradient_background(self, draw: ImageDraw.Draw, x: int, y: int, width: int, height: int, 
                                start_color: Tuple[int, int, int, int], end_color: Tuple[int, int, int, int]):
        """Add a gradient background for better text readability."""
        for i in range(height):
            # Calculate gradient
            progress = i / height
            r = int(start_color[0] * (1 - progress) + end_color[0] * progress)
            g = int(start_color[1] * (1 - progress) + end_color[1] * progress)
            b = int(start_color[2] * (1 - progress) + end_color[2] * progress)
            a = int(start_color[3] * (1 - progress) + end_color[3] * progress)
            
            draw.line([(x, y + i), (x + width, y + i)], fill=(r, g, b, a))
    
    def _add_centered_text(self, 
                          draw: ImageDraw.Draw, 
                          text: str, 
                          y_position: int, 
                          font_size: int, 
                          color: Tuple[int, int, int], 
                          max_width: int,
                          bold: bool = False):
        """Add centered text with enhanced styling."""
        
        # Get font
        font = self._get_font(font_size, bold)
        
        # Wrap text
        lines = self._wrap_text(text, font, max_width)
        
        # Calculate total height
        line_height = font_size + 10
        total_height = len(lines) * line_height
        
        # Start position
        start_y = y_position - (total_height // 2)
        
        # Add text shadow for better readability
        shadow_offset = 2
        shadow_color = (0, 0, 0, 100)
        
        for i, line in enumerate(lines):
            # Get text size
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            
            # Center horizontally
            x = (IMAGE_WIDTH - text_width) // 2
            
            # Calculate y position
            y = start_y + (i * line_height)
            
            # Draw shadow
            draw.text((x + shadow_offset, y + shadow_offset), line, font=font, fill=shadow_color)
            
            # Draw main text
            draw.text((x, y), line, font=font, fill=color)
        """Add centered text with word wrapping."""
        
        font = self._get_font(font_size, bold)
        
        # Wrap text to fit width
        wrapped_lines = self._wrap_text(text, font, max_width)
        
        # Calculate total text height
        line_height = font_size + 10
        total_height = len(wrapped_lines) * line_height
        
        # Starting Y position (centered vertically around y_position)
        start_y = y_position - (total_height // 2)
        
        # Draw each line
        for i, line in enumerate(wrapped_lines):
            line_y = start_y + (i * line_height)
            
            # Get text width for centering
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            
            # Center horizontally
            x = (IMAGE_WIDTH - text_width) // 2
            
            # Draw text
            draw.text((x, line_y), line, font=font, fill=color)
    
    def _wrap_text(self, text: str, font: ImageFont.ImageFont, max_width: int) -> List[str]:
        """Wrap text to fit within max_width."""
        
        lines = []
        words = text.split()
        
        if not words:
            return [text]
        
        current_line = words[0]
        
        for word in words[1:]:
            # Test if adding this word would exceed max width
            test_line = current_line + " " + word
            bbox = font.getbbox(test_line)
            line_width = bbox[2] - bbox[0]
            
            if line_width <= max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word
        
        lines.append(current_line)
        return lines
    
    def _add_slide_indicator(self, draw: ImageDraw.Draw, current_slide: int, total_slides: int):
        """Add a slide indicator (dots) at the bottom."""
        
        dot_size = 8
        dot_spacing = 20
        total_width = (total_slides * dot_size) + ((total_slides - 1) * dot_spacing)
        start_x = (IMAGE_WIDTH - total_width) // 2
        y = IMAGE_HEIGHT - 60
        
        for i in range(total_slides):
            x = start_x + (i * (dot_size + dot_spacing))
            color = COLORS['white'] if i + 1 == current_slide else (128, 128, 128)
            draw.ellipse([x, y, x + dot_size, y + dot_size], fill=color)
    
    def _load_fonts(self) -> Dict[str, ImageFont.ImageFont]:
        """Load fonts for text rendering."""
        
        fonts = {}
        
        # Try to load system fonts, fallback to default
        font_paths = [
            "/System/Library/Fonts/Helvetica.ttc",  # macOS
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",  # Linux
            "C:/Windows/Fonts/arial.ttf",  # Windows
        ]
        
        for size_name, size in FONT_SIZES.items():
            try:
                font_loaded = False
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        fonts[f"{size_name}_regular"] = ImageFont.truetype(font_path, size)
                        if "Bold" in font_path or font_path.endswith("Bold.ttf"):
                            fonts[f"{size_name}_bold"] = ImageFont.truetype(font_path, size)
                        font_loaded = True
                        break
                
                if not font_loaded:
                    fonts[f"{size_name}_regular"] = ImageFont.load_default()
                    fonts[f"{size_name}_bold"] = ImageFont.load_default()
                    
            except Exception:
                fonts[f"{size_name}_regular"] = ImageFont.load_default()
                fonts[f"{size_name}_bold"] = ImageFont.load_default()
        
        return fonts
    
    def _get_font(self, size: int, bold: bool = False) -> ImageFont.ImageFont:
        """Get font for given size and style."""
        
        # Find the closest font size
        closest_size_name = 'body'
        for size_name, font_size in FONT_SIZES.items():
            if abs(font_size - size) < abs(FONT_SIZES[closest_size_name] - size):
                closest_size_name = size_name
        
        font_key = f"{closest_size_name}_{'bold' if bold else 'regular'}"
        return self.fonts.get(font_key, ImageFont.load_default())
    
    def _create_text_only_slide(self, text: str, slide_type: str) -> str:
        """Create a simple text-only slide as fallback."""
        
        try:
            # Create a simple background
            img = Image.new('RGB', (IMAGE_WIDTH, IMAGE_HEIGHT), (245, 245, 245))
            draw = ImageDraw.Draw(img)
            
            # Add title
            self._add_centered_text(
                draw,
                slide_type,
                y_position=200,
                font_size=FONT_SIZES['title'],
                color=COLORS['black'],
                max_width=IMAGE_WIDTH - 80,
                bold=True
            )
            
            # Add main text
            self._add_centered_text(
                draw,
                text,
                y_position=IMAGE_HEIGHT//2 + 100,
                font_size=FONT_SIZES['body'],
                color=COLORS['black'],
                max_width=IMAGE_WIDTH - 100
            )
            
            # Save the slide
            output_path = os.path.join(SLIDES_DIR, f"fallback_{slide_type.lower().replace(' ', '_')}.png")
            img.save(output_path, 'PNG', quality=95)
            
            return output_path
            
        except Exception as e:
            print(f"Failed to create fallback slide: {str(e)}")
            return ""