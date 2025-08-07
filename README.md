# Instagram Content Creator 📸

A multi-step content creation agent that generates Instagram carousel slides from news article URLs, combining AI-generated visuals with summarized insights.

## 🌟 Features

- **Article Extraction**: Automatically scrapes and cleans content from news URLs
- **Smart Summarization**: Creates 4-5 engaging bullet points using AI
- **Image Generation**: Generates custom AI art using OpenAI's DALL-E
- **Slide Design**: Combines images with professional text overlays
- **Instagram Ready**: Outputs 1080×1350 portrait format slides
- **Complete Package**: Hero slide, content slides, and CTA slide

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone or download the project**
```bash
git clone <repository-url>
cd instagram-content-creator
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### Basic Usage

```bash
python instagram_content_creator.py "https://example.com/news-article"
```

## 📖 Detailed Usage

### Command Line Options

```bash
python instagram_content_creator.py <article_url> [options]

Arguments:
  article_url          URL of the news article to process

Options:
  --output-dir DIR     Custom output directory (default: ./output)
  --help              Show help message
```

### Example Commands

```bash
# Basic usage
python instagram_content_creator.py "https://techcrunch.com/2024/01/15/ai-breakthrough/"

# Custom output directory
python instagram_content_creator.py "https://news.com/article" --output-dir "./my-content"
```

## 📁 Output Structure

The tool creates the following output structure:

```
output/
├── slides/                 # Final Instagram slides
│   ├── slide_1_hero.png   # Hero slide with title
│   ├── slide_2_content.png # Content slides (4-5)
│   ├── slide_3_content.png
│   ├── slide_4_content.png
│   ├── slide_5_content.png
│   └── slide_cta.png      # Call-to-action slide
├── images/                 # AI-generated background images
│   ├── hero.png
│   ├── slide_2.png
│   └── ...
├── metadata_YYYYMMDD_HHMMSS.json  # Complete metadata
└── report_YYYYMMDD_HHMMSS.txt     # Human-readable report
```

## 🛠️ Configuration

### Environment Variables

Create a `.env` file with your settings:

```env
# Required
OPENAI_API_KEY=your_api_key_here

# Optional customizations
IMAGE_WIDTH=1080
IMAGE_HEIGHT=1350
MAX_BULLET_POINTS=5
MIN_BULLET_POINTS=4
MAX_WORDS_PER_BULLET=25
```

### Advanced Configuration

Edit `config.py` to customize:

- Font sizes and colors
- Image dimensions
- Content limits
- Output directories

## 📊 Example Output

### Slide Types Generated

1. **Hero Slide**: Article title with engaging background
2. **Content Slides**: 4-5 bullet points with custom visuals
3. **CTA Slide**: Call-to-action encouraging engagement

### Metadata Format

```json
{
  "timestamp": "20240115_143022",
  "article": {
    "url": "https://example.com/article",
    "title": "Article Title",
    "word_count": 1250
  },
  "content": {
    "bullet_points": [
      {
        "headline": "Key Point 1",
        "text": "Detailed explanation...",
        "hashtags": ["tech", "innovation"]
      }
    ],
    "slide_count": 6
  },
  "output": {
    "download_links": [
      {
        "slide": "slide_1",
        "filename": "slide_1_hero.png",
        "size_kb": 245.8,
        "type": "hero"
      }
    ]
  }
}
```

## 🎨 Customization

### Image Styles

The tool generates diverse image styles based on content:
- Technology: Futuristic, digital aesthetics
- Business: Professional, corporate environments  
- Science: Clean, laboratory settings
- General: Modern, abstract designs

### Text Overlay Design

- Semi-transparent backgrounds for readability
- Professional typography with multiple font sizes
- Automatic text wrapping and centering
- Slide indicators and navigation hints

## 🔧 Troubleshooting

### Common Issues

**OpenAI API Key Error**
```bash
ValueError: OpenAI API key not found
```
Solution: Ensure your `.env` file contains a valid `OPENAI_API_KEY`

**Article Extraction Failed**
```bash
Failed to extract article from URL
```
Solution: Check that the URL is accessible and contains substantial text content

**Image Generation Failed**
```bash
DALL-E API failed
```
Solution: The tool will automatically use fallback gradient images

### Fallback Modes

The tool includes robust fallback mechanisms:
- If AI image generation fails → Uses gradient backgrounds
- If summarization fails → Uses manual content parsing
- If fonts aren't available → Uses system defaults

## 📚 API Reference

### Main Class: `InstagramContentCreator`

```python
from instagram_content_creator import InstagramContentCreator

creator = InstagramContentCreator()
result = creator.create_content("https://example.com/article")

# Returns:
{
    'success': True,
    'metadata': {...},
    'slide_files': {...},
    'output_directory': './output'
}
```

### Individual Components

```python
# Article extraction only
from article_extractor import ArticleExtractor
extractor = ArticleExtractor()
article = extractor.extract_article(url)

# Content summarization only
from content_summarizer import ContentSummarizer
summarizer = ContentSummarizer()
bullets = summarizer.create_bullet_summary(title, content)
```

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional image generation providers
- More article source compatibility
- Enhanced text styling options
- Batch processing capabilities

## 📄 License

This project is open source. Please check the license file for details.

## ⚠️ Notes

- Requires active OpenAI API key with DALL-E access
- Rate limits apply based on your OpenAI plan
- Generated images are subject to OpenAI's usage policies
- Article extraction success varies by website structure

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review your API key configuration
3. Ensure all dependencies are installed correctly
4. Check that the article URL is publicly accessible