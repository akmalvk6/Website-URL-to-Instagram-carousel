import openai
from typing import List, Dict
import re
from config import OPENAI_API_KEY


class ImagePromptGenerator:
    """Generate detailed image prompts for AI art generation based on article content."""
    
    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY in your environment.")
        openai.api_key = OPENAI_API_KEY
    
    def generate_prompts(self, title: str, bullet_points: List[Dict[str, str]]) -> Dict[str, str]:
        """Generate image prompts for hero slide and each bullet point."""
        
        prompts = {}
        
        # Generate hero image prompt
        prompts['hero'] = self._generate_hero_prompt(title)
        
        # Generate prompts for each bullet point
        for i, bullet in enumerate(bullet_points):
            prompt_key = f'slide_{i+2}'  # Start from slide 2 (slide 1 is hero)
            prompts[prompt_key] = self._generate_bullet_prompt(bullet)
        
        # Generate CTA slide prompt
        prompts[f'slide_{len(bullet_points)+2}'] = self._generate_cta_prompt()
        
        return prompts
    
    def _generate_hero_prompt(self, title: str) -> str:
        """Generate a hero image prompt based on the article title."""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert at creating detailed image prompts for DALL-E and Midjourney. You specialize in creating visually striking, Instagram-worthy images."},
                    {"role": "user", "content": self._build_hero_prompt_request(title)}
                ],
                max_tokens=200,
                temperature=0.8
            )
            
            prompt = response.choices[0].message.content.strip()
            return self._enhance_prompt(prompt, "hero")
            
        except Exception as e:
            # Fallback hero prompt
            return self._fallback_hero_prompt(title)
    
    def _generate_bullet_prompt(self, bullet: Dict[str, str]) -> str:
        """Generate an image prompt for a specific bullet point."""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert at creating detailed image prompts for DALL-E and Midjourney. Create visually appealing images that complement text content for social media."},
                    {"role": "user", "content": self._build_bullet_prompt_request(bullet)}
                ],
                max_tokens=150,
                temperature=0.8
            )
            
            prompt = response.choices[0].message.content.strip()
            return self._enhance_prompt(prompt, "content")
            
        except Exception as e:
            # Fallback bullet prompt
            return self._fallback_bullet_prompt(bullet)
    
    def _build_hero_prompt_request(self, title: str) -> str:
        """Build the prompt request for hero image generation."""
        return f"""
        Create a detailed image prompt for a hero image based on this article title: "{title}"

        Requirements:
        - The image should be eye-catching and professional
        - Suitable for Instagram (portrait orientation)
        - Visually represent the main theme or concept
        - Modern, clean aesthetic
        - High contrast for text overlay
        - No text or words in the image itself

        Return only the image prompt, no explanations.
        Style should be: "Professional photography, modern aesthetic, [your creative description], dramatic lighting, high quality, Instagram-worthy"
        """
    
    def _build_bullet_prompt_request(self, bullet: Dict[str, str]) -> str:
        """Build the prompt request for bullet point image generation."""
        headline = bullet.get('headline', '')
        text = bullet.get('text', '')
        
        return f"""
        Create a detailed image prompt for this content:
        Headline: {headline}
        Content: {text}

        Requirements:
        - Visual metaphor or representation of the content
        - Professional, Instagram-suitable aesthetic
        - Portrait orientation (1080x1350)
        - Good contrast for text overlay
        - Modern, clean style
        - No text or words in the image

        Return only the image prompt, no explanations.
        Style should be: "Professional illustration/photography, modern design, [your creative description], clean aesthetic, high quality"
        """
    
    def _generate_cta_prompt(self) -> str:
        """Generate a call-to-action slide prompt."""
        return self._enhance_prompt(
            "Engaging conversation bubbles, speech balloons floating in modern space, "
            "clean minimal design, soft gradients, interactive symbols, social media icons, "
            "friendly and inviting atmosphere",
            "cta"
        )
    
    def _enhance_prompt(self, base_prompt: str, prompt_type: str) -> str:
        """Enhance the base prompt with technical specifications."""
        
        # Clean up the prompt
        base_prompt = re.sub(r'\n+', ' ', base_prompt).strip()
        
        # Add style enhancements based on type
        if prompt_type == "hero":
            style_additions = ", dramatic composition, editorial style, magazine quality, trending on social media"
        elif prompt_type == "content":
            style_additions = ", clean composition, professional graphic design, social media optimized"
        else:  # CTA
            style_additions = ", user-friendly design, engagement-focused, social media aesthetic"
        
        # Technical specifications
        technical_specs = ", portrait orientation, 1080x1350 aspect ratio, high resolution, professional quality, no text overlay"
        
        enhanced_prompt = f"{base_prompt}{style_additions}{technical_specs}"
        
        return enhanced_prompt[:500]  # Limit prompt length
    
    def _fallback_hero_prompt(self, title: str) -> str:
        """Fallback hero prompt if AI generation fails."""
        # Analyze title for keywords
        keywords = self._extract_keywords(title)
        
        if any(word in title.lower() for word in ['ai', 'artificial', 'intelligence', 'tech']):
            base = "Futuristic AI neural network, glowing circuits, digital brain, cyber aesthetics"
        elif any(word in title.lower() for word in ['climate', 'environment', 'green', 'energy']):
            base = "Clean energy landscape, wind turbines, solar panels, green technology, sustainable future"
        elif any(word in title.lower() for word in ['business', 'finance', 'market', 'economy']):
            base = "Modern business district, glass buildings, financial graphics, professional environment"
        elif any(word in title.lower() for word in ['health', 'medical', 'science']):
            base = "Modern medical laboratory, scientific equipment, clean research environment"
        else:
            base = "Abstract modern background, geometric patterns, professional composition"
        
        return self._enhance_prompt(base, "hero")
    
    def _fallback_bullet_prompt(self, bullet: Dict[str, str]) -> str:
        """Fallback bullet prompt if AI generation fails."""
        text = bullet.get('text', '').lower()
        
        if any(word in text for word in ['data', 'analytics', 'numbers', 'statistics']):
            base = "Data visualization, clean charts and graphs, modern infographic style"
        elif any(word in text for word in ['people', 'users', 'customers', 'community']):
            base = "Diverse group of people, community interaction, modern social setting"
        elif any(word in text for word in ['technology', 'digital', 'app', 'software']):
            base = "Digital interface, modern technology, sleek user experience design"
        elif any(word in text for word in ['growth', 'increase', 'rise', 'success']):
            base = "Upward trending arrows, growth metaphors, success visualization"
        else:
            base = "Clean modern abstract design, professional aesthetic, minimalist composition"
        
        return self._enhance_prompt(base, "content")
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract meaningful keywords from text."""
        # Simple keyword extraction
        words = re.findall(r'\b\w+\b', text.lower())
        # Filter out common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'}
        keywords = [word for word in words if word not in stop_words and len(word) > 3]
        return keywords[:5]  # Return top 5 keywords