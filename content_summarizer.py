import openai
from typing import List, Dict
import json
import re
from config import OPENAI_API_KEY, MAX_BULLET_POINTS, MIN_BULLET_POINTS, MAX_WORDS_PER_BULLET


class ContentSummarizer:
    """Generate Instagram-friendly bullet point summaries from article content."""
    
    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY in your environment.")
        openai.api_key = OPENAI_API_KEY
    
    def create_bullet_summary(self, title: str, content: str) -> List[Dict[str, str]]:
        """Create 4-5 key bullet points summarizing the article."""
        
        prompt = self._build_summarization_prompt(title, content)
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert content creator specializing in Instagram content. You create engaging, shareable summaries that capture attention."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.7
            )
            
            summary_text = response.choices[0].message.content
            bullet_points = self._parse_bullet_points(summary_text)
            
            # Validate and clean bullet points
            cleaned_bullets = self._clean_bullet_points(bullet_points)
            
            return cleaned_bullets
            
        except Exception as e:
            raise Exception(f"Failed to generate summary: {str(e)}")
    
    def _build_summarization_prompt(self, title: str, content: str) -> str:
        """Build the prompt for summarization."""
        
        # Truncate content if too long (to stay within token limits)
        max_content_words = 1500
        content_words = content.split()
        if len(content_words) > max_content_words:
            content = ' '.join(content_words[:max_content_words]) + "..."
        
        prompt = f"""
        Create an Instagram carousel summary of this news article. The summary should be engaging, informative, and optimized for social media sharing.

        Article Title: {title}
        Article Content: {content}

        Requirements:
        1. Create {MIN_BULLET_POINTS}-{MAX_BULLET_POINTS} key bullet points
        2. Each bullet point should be {MAX_WORDS_PER_BULLET} words or less
        3. Use engaging, conversational language suitable for Instagram
        4. Focus on the most important and interesting aspects
        5. Make each point standalone and impactful
        6. Use emojis sparingly but effectively

        Format your response as a JSON array with this structure:
        [
            {{
                "headline": "Short catchy headline (5-8 words)",
                "text": "Main bullet point content (15-25 words)",
                "hashtags": ["relevant", "hashtags", "for", "this", "point"]
            }}
        ]

        Example format:
        [
            {{
                "headline": "AI Revolution Begins",
                "text": "Tech giants are investing billions in artificial intelligence, reshaping how we work and live forever.",
                "hashtags": ["AI", "technology", "future", "innovation"]
            }}
        ]
        """
        
        return prompt
    
    def _parse_bullet_points(self, summary_text: str) -> List[Dict[str, str]]:
        """Parse bullet points from the API response."""
        try:
            # Try to extract JSON from the response
            json_match = re.search(r'\[.*\]', summary_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                bullet_points = json.loads(json_str)
                return bullet_points
            else:
                # Fallback: parse manually if JSON format failed
                return self._manual_parse_bullets(summary_text)
        except json.JSONDecodeError:
            return self._manual_parse_bullets(summary_text)
    
    def _manual_parse_bullets(self, text: str) -> List[Dict[str, str]]:
        """Manually parse bullet points if JSON parsing fails."""
        lines = text.strip().split('\n')
        bullet_points = []
        
        current_bullet = {}
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Look for bullet point indicators
            if any(indicator in line.lower() for indicator in ['•', '-', '1.', '2.', '3.', '4.', '5.']):
                if current_bullet:
                    bullet_points.append(current_bullet)
                    current_bullet = {}
                
                # Extract text after bullet indicator
                clean_text = re.sub(r'^[•\-\d\.]+\s*', '', line)
                current_bullet = {
                    "headline": clean_text[:50] + "..." if len(clean_text) > 50 else clean_text,
                    "text": clean_text,
                    "hashtags": ["news", "trending"]
                }
        
        # Add the last bullet point
        if current_bullet:
            bullet_points.append(current_bullet)
        
        return bullet_points[:MAX_BULLET_POINTS]
    
    def _clean_bullet_points(self, bullet_points: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Clean and validate bullet points."""
        cleaned = []
        
        for i, bullet in enumerate(bullet_points):
            if len(cleaned) >= MAX_BULLET_POINTS:
                break
                
            # Ensure required fields exist
            headline = bullet.get('headline', f'Key Point {i+1}')
            text = bullet.get('text', '')
            hashtags = bullet.get('hashtags', ['news'])
            
            # Clean text
            text = re.sub(r'\s+', ' ', text).strip()
            headline = re.sub(r'\s+', ' ', headline).strip()
            
            # Validate length
            if len(text.split()) > MAX_WORDS_PER_BULLET:
                words = text.split()
                text = ' '.join(words[:MAX_WORDS_PER_BULLET]) + "..."
            
            if text and len(text) > 10:  # Minimum viable content
                cleaned.append({
                    'headline': headline[:80],  # Limit headline length
                    'text': text,
                    'hashtags': hashtags[:5] if isinstance(hashtags, list) else ['news']
                })
        
        # Ensure we have at least minimum bullet points
        while len(cleaned) < MIN_BULLET_POINTS and len(cleaned) < len(bullet_points):
            cleaned.append({
                'headline': f'Additional Insight {len(cleaned) + 1}',
                'text': 'This article contains important information worth sharing.',
                'hashtags': ['news', 'important']
            })
        
        return cleaned
    
    def create_hero_summary(self, title: str, bullet_points: List[Dict[str, str]]) -> Dict[str, str]:
        """Create a hero slide summary."""
        return {
            'type': 'hero',
            'headline': title,
            'text': f"Breaking down {len(bullet_points)} key insights from this story",
            'hashtags': ['breaking', 'news', 'insights']
        }