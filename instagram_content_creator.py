#!/usr/bin/env python3
"""
Instagram Content Creator

A multi-step content creation agent that generates Instagram carousel slides
from news article URLs, combining AI-generated images with summarized insights.

Usage:
    python instagram_content_creator.py <article_url>
"""

import os
import sys
import json
import argparse
from datetime import datetime
from typing import Dict, List

from article_extractor import ArticleExtractor
from content_summarizer import ContentSummarizer
from image_prompt_generator import ImagePromptGenerator
from image_generator import ImageGenerator
from slide_designer import SlideDesigner
from config import OUTPUT_DIR, SLIDES_DIR, IMAGES_DIR


class InstagramContentCreator:
    """Main orchestrator class for creating Instagram content from news articles."""
    
    def __init__(self):
        """Initialize all components."""
        self.article_extractor = ArticleExtractor()
        self.content_summarizer = ContentSummarizer()
        self.image_prompt_generator = ImagePromptGenerator()
        self.image_generator = ImageGenerator()
        self.slide_designer = SlideDesigner()
        
        # Ensure output directories exist
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        os.makedirs(SLIDES_DIR, exist_ok=True)
        os.makedirs(IMAGES_DIR, exist_ok=True)
    
    def create_content(self, article_url: str) -> Dict:
        """
        Main method to create Instagram content from article URL.
        
        Args:
            article_url: URL of the news article
            
        Returns:
            Dictionary containing metadata and file paths of created content
        """
        
        print(f"🚀 Starting Instagram content creation for: {article_url}\n")
        
        try:
            # Step 1: Extract article content
            print("📄 Step 1: Extracting article content...")
            article_data = self._extract_article_content(article_url)
            
            # Step 2: Create summary bullet points
            print("\n✍️ Step 2: Creating summary bullet points...")
            bullet_points = self._create_content_summary(article_data)
            
            # Step 3: Generate image prompts
            print("\n🎨 Step 3: Generating image prompts...")
            image_prompts = self._generate_image_prompts(article_data['title'], bullet_points)
            
            # Step 4: Generate AI images
            print("\n🖼️ Step 4: Generating AI images...")
            image_paths = self._generate_images(image_prompts)
            
            # Step 5: Create final slides
            print("\n📊 Step 5: Creating carousel slides...")
            slide_paths = self._create_slides(bullet_points, image_paths, article_data['title'])
            
            # Step 6: Generate output metadata
            print("\n🗂️ Step 6: Generating output files...")
            result = self._generate_output(article_data, bullet_points, image_prompts, image_paths, slide_paths)
            
            print(f"\n✅ Content creation completed successfully!")
            print(f"📁 Output directory: {OUTPUT_DIR}")
            print(f"🖼️ Slide count: {len(slide_paths)}")
            
            return result
            
        except Exception as e:
            print(f"\n❌ Error during content creation: {str(e)}")
            raise
    
    def _extract_article_content(self, url: str) -> Dict:
        """Extract and validate article content."""
        
        if not self.article_extractor.validate_url(url):
            raise ValueError(f"Invalid URL: {url}")
        
        article_data = self.article_extractor.extract_article(url)
        
        if not article_data['content'] or len(article_data['content']) < 100:
            raise ValueError("Article content is too short or could not be extracted")
        
        print(f"   ✓ Extracted: {article_data['title']}")
        print(f"   ✓ Word count: {article_data['word_count']}")
        
        return article_data
    
    def _create_content_summary(self, article_data: Dict) -> List[Dict[str, str]]:
        """Create bullet point summary of the article."""
        
        bullet_points = self.content_summarizer.create_bullet_summary(
            article_data['title'], 
            article_data['content']
        )
        
        if not bullet_points:
            raise ValueError("Failed to generate content summary")
        
        print(f"   ✓ Generated {len(bullet_points)} bullet points")
        for i, bullet in enumerate(bullet_points, 1):
            print(f"   {i}. {bullet['headline']}")
        
        return bullet_points
    
    def _generate_image_prompts(self, title: str, bullet_points: List[Dict[str, str]]) -> Dict[str, str]:
        """Generate image prompts for all slides."""
        
        image_prompts = self.image_prompt_generator.generate_prompts(title, bullet_points)
        
        print(f"   ✓ Generated {len(image_prompts)} image prompts")
        for slide_key in image_prompts.keys():
            print(f"   - {slide_key}")
        
        return image_prompts
    
    def _generate_images(self, image_prompts: Dict[str, str]) -> Dict[str, str]:
        """Generate AI images from prompts."""
        
        # Validate API key first
        if not self.image_generator.validate_api_key():
            print("   ⚠️ Warning: OpenAI API key not valid, using fallback images")
            return self._create_fallback_images(image_prompts)
        
        image_paths = self.image_generator.generate_images(image_prompts)
        
        print(f"   ✓ Generated {len(image_paths)} images")
        return image_paths
    
    def _create_fallback_images(self, image_prompts: Dict[str, str]) -> Dict[str, str]:
        """Create fallback images when AI generation fails."""
        
        image_paths = {}
        for slide_key in image_prompts.keys():
            fallback_path = self.image_generator._create_fallback_image(slide_key)
            if fallback_path:
                image_paths[slide_key] = fallback_path
        
        return image_paths
    
    def _create_slides(self, bullet_points: List[Dict[str, str]], image_paths: Dict[str, str], title: str) -> Dict[str, str]:
        """Create final carousel slides."""
        
        slide_paths = self.slide_designer.create_slides(bullet_points, image_paths, title)
        
        print(f"   ✓ Created {len(slide_paths)} carousel slides")
        for slide_key, slide_path in slide_paths.items():
            if os.path.exists(slide_path):
                print(f"   - {slide_key}: {os.path.basename(slide_path)}")
        
        return slide_paths
    
    def _generate_output(self, 
                        article_data: Dict, 
                        bullet_points: List[Dict[str, str]], 
                        image_prompts: Dict[str, str], 
                        image_paths: Dict[str, str], 
                        slide_paths: Dict[str, str]) -> Dict:
        """Generate final output metadata and files."""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create metadata
        metadata = {
            'timestamp': timestamp,
            'article': {
                'url': article_data['url'],
                'title': article_data['title'],
                'word_count': article_data['word_count']
            },
            'content': {
                'bullet_points': bullet_points,
                'slide_count': len(slide_paths)
            },
            'generation': {
                'image_prompts': image_prompts,
                'image_paths': {k: os.path.basename(v) for k, v in image_paths.items()},
                'slide_paths': {k: os.path.basename(v) for k, v in slide_paths.items()}
            },
            'output': {
                'slides_directory': SLIDES_DIR,
                'images_directory': IMAGES_DIR,
                'download_links': self._create_download_links(slide_paths)
            }
        }
        
        # Save metadata to JSON file
        metadata_path = os.path.join(OUTPUT_DIR, f"metadata_{timestamp}.json")
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print(f"   ✓ Metadata saved: {os.path.basename(metadata_path)}")
        
        # Create a summary report
        report_path = self._create_summary_report(metadata, timestamp)
        
        return {
            'success': True,
            'metadata': metadata,
            'metadata_file': metadata_path,
            'report_file': report_path,
            'slide_files': slide_paths,
            'output_directory': OUTPUT_DIR
        }
    
    def _create_download_links(self, slide_paths: Dict[str, str]) -> List[Dict[str, str]]:
        """Create download link information for slides."""
        
        download_links = []
        
        # Sort slides by number
        sorted_slides = sorted(slide_paths.items(), key=lambda x: x[0])
        
        for slide_key, slide_path in sorted_slides:
            if os.path.exists(slide_path):
                file_size = os.path.getsize(slide_path)
                download_links.append({
                    'slide': slide_key,
                    'filename': os.path.basename(slide_path),
                    'path': slide_path,
                    'size_kb': round(file_size / 1024, 1),
                    'type': 'hero' if 'hero' in slide_key else 'cta' if 'cta' in slide_key else 'content'
                })
        
        return download_links
    
    def _create_summary_report(self, metadata: Dict, timestamp: str) -> str:
        """Create a human-readable summary report."""
        
        report_path = os.path.join(OUTPUT_DIR, f"report_{timestamp}.txt")
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("INSTAGRAM CONTENT CREATION REPORT\n")
            f.write("=" * 50 + "\n\n")
            
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Article: {metadata['article']['title']}\n")
            f.write(f"Source: {metadata['article']['url']}\n")
            f.write(f"Word Count: {metadata['article']['word_count']}\n\n")
            
            f.write("CONTENT SUMMARY\n")
            f.write("-" * 20 + "\n")
            for i, bullet in enumerate(metadata['content']['bullet_points'], 1):
                f.write(f"Slide {i+1}: {bullet['headline']}\n")
                f.write(f"Text: {bullet['text']}\n")
                f.write(f"Hashtags: {', '.join(bullet['hashtags'])}\n\n")
            
            f.write("OUTPUT FILES\n")
            f.write("-" * 20 + "\n")
            for link in metadata['output']['download_links']:
                f.write(f"• {link['filename']} ({link['size_kb']} KB) - {link['type']} slide\n")
            
            f.write(f"\nAll files saved to: {OUTPUT_DIR}\n")
        
        print(f"   ✓ Report saved: {os.path.basename(report_path)}")
        return report_path


def main():
    """Main entry point for the script."""
    
    parser = argparse.ArgumentParser(description='Generate Instagram carousel content from news articles')
    parser.add_argument('url', help='URL of the news article to process')
    parser.add_argument('--output-dir', help='Output directory (default: ./output)')
    
    args = parser.parse_args()
    
    # Override output directory if specified
    if args.output_dir:
        import config
        config.OUTPUT_DIR = args.output_dir
        config.SLIDES_DIR = os.path.join(args.output_dir, 'slides')
        config.IMAGES_DIR = os.path.join(args.output_dir, 'images')
    
    try:
        # Create the content creator
        creator = InstagramContentCreator()
        
        # Generate content
        result = creator.create_content(args.url)
        
        if result['success']:
            print(f"\n🎉 Success! Check the output directory for your Instagram carousel slides:")
            print(f"📁 {result['output_directory']}")
            
            # List the generated slides
            print(f"\n📸 Generated slides:")
            for link in result['metadata']['output']['download_links']:
                print(f"  • {link['filename']} ({link['size_kb']} KB)")
            
        else:
            print("❌ Content creation failed")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⏹️ Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()