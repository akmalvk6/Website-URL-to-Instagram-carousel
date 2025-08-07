import requests
from bs4 import BeautifulSoup
import re
from typing import Dict, Optional
from urllib.parse import urljoin, urlparse


class ArticleExtractor:
    """Extract clean article content from news URLs."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def extract_article(self, url: str) -> Dict[str, str]:
        """Extract article content from URL."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract basic metadata
            title = self._extract_title(soup)
            content = self._extract_content(soup)
            
            return {
                'url': url,
                'title': title,
                'content': content,
                'word_count': len(content.split()) if content else 0
            }
            
        except Exception as e:
            raise Exception(f"Failed to extract article from {url}: {str(e)}")
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract article title."""
        # Try multiple title selectors
        title_selectors = [
            'h1',
            '[property="og:title"]',
            'title',
            '.article-title',
            '.post-title',
            '.entry-title'
        ]
        
        for selector in title_selectors:
            element = soup.select_one(selector)
            if element:
                title = element.get('content') if element.name == 'meta' else element.get_text()
                if title and len(title.strip()) > 0:
                    return title.strip()
        
        return "Untitled Article"
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main article content."""
        # Remove unwanted elements
        for element in soup.find_all(['script', 'style', 'nav', 'footer', 'header', 'aside', 'form']):
            element.decompose()
        
        # Try to find main content using common selectors
        content_selectors = [
            'article',
            '[role="main"]',
            '.article-content',
            '.post-content',
            '.entry-content',
            '.content',
            'main'
        ]
        
        content_element = None
        for selector in content_selectors:
            element = soup.select_one(selector)
            if element:
                content_element = element
                break
        
        # If no specific content container found, look for paragraphs
        if not content_element:
            paragraphs = soup.find_all('p')
            if paragraphs:
                # Find the section with the most paragraphs
                content_element = soup
        
        if content_element:
            # Extract text from paragraphs
            paragraphs = content_element.find_all('p')
            text_content = []
            
            for p in paragraphs:
                text = p.get_text().strip()
                if len(text) > 50:  # Filter out short paragraphs
                    text_content.append(text)
            
            content = '\n\n'.join(text_content)
            
            # Clean up the content
            content = re.sub(r'\n{3,}', '\n\n', content)  # Remove excessive newlines
            content = re.sub(r'\s{2,}', ' ', content)     # Remove excessive spaces
            
            return content.strip()
        
        return ""
    
    def validate_url(self, url: str) -> bool:
        """Validate if URL is accessible."""
        try:
            parsed = urlparse(url)
            return all([parsed.scheme, parsed.netloc])
        except:
            return False