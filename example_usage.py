#!/usr/bin/env python3
"""
Example usage of the Instagram Content Creator

This script demonstrates how to use the Instagram Content Creator
to generate carousel slides from news articles.
"""

import os
from instagram_content_creator import InstagramContentCreator

def main():
    """Example usage of the content creator."""
    
    # Example news article URLs (these are just examples)
    example_urls = [
        "https://www.bbc.com/news/technology",  # Tech news
        "https://techcrunch.com/",  # Startup news  
        "https://www.theverge.com/",  # Technology coverage
    ]
    
    # For this example, we'll create a mock article
    print("📱 Instagram Content Creator - Example Usage\n")
    
    # Initialize the creator
    try:
        creator = InstagramContentCreator()
        print("✅ Content creator initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize creator: {e}")
        print("\n💡 Make sure you have:")
        print("   1. Installed all dependencies: pip install -r requirements.txt")
        print("   2. Set up your .env file with OPENAI_API_KEY")
        return
    
    # You can test with any public news article URL
    test_url = "https://example.com/test-article"  # Replace with a real URL
    
    print(f"\n🔗 Testing with URL: {test_url}")
    print("Note: Replace this with a real news article URL to test")
    
    # Example of how to use the creator
    try:
        print("\n🚀 This is how you would use the content creator:")
        print(f"result = creator.create_content('{test_url}')")
        print("\nThe process would:")
        print("1. 📄 Extract article content from the URL")
        print("2. ✍️ Create 4-5 bullet point summaries")
        print("3. 🎨 Generate image prompts for each slide")
        print("4. 🖼️ Create AI images using DALL-E")
        print("5. 📊 Design carousel slides with text overlays")
        print("6. 🗂️ Save all files and generate metadata")
        
        # Show expected output structure
        print("\n📁 Expected output structure:")
        print("output/")
        print("├── slides/")
        print("│   ├── slide_1_hero.png")
        print("│   ├── slide_2_content.png")
        print("│   ├── slide_3_content.png")
        print("│   ├── slide_4_content.png")
        print("│   ├── slide_5_content.png")
        print("│   └── slide_cta.png")
        print("├── images/")
        print("│   ├── hero.png")
        print("│   └── slide_*.png")
        print("├── metadata_YYYYMMDD_HHMMSS.json")
        print("└── report_YYYYMMDD_HHMMSS.txt")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()