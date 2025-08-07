import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
HUGGINGFACE_API_KEY = os.getenv('HUGGINGFACE_API_KEY')
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')

# LLM Provider Selection
LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'openai').lower()  # openai, huggingface, google, anthropic, ollama

# Ollama Configuration (for local models)
OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama2')  # llama2, mistral, codellama, etc.

# Image Generation Settings
IMAGE_WIDTH = 1080
IMAGE_HEIGHT = 1350
IMAGE_FORMAT = 'PNG'

# Content Settings
MAX_BULLET_POINTS = 5
MIN_BULLET_POINTS = 4
MAX_WORDS_PER_BULLET = 25

# Slide Design Settings
FONT_SIZES = {
    'title': 72,
    'subtitle': 48,
    'body': 36,
    'caption': 24
}

COLORS = {
    'white': (255, 255, 255),
    'black': (0, 0, 0),
    'primary': (29, 161, 242),  # Instagram blue
    'accent': (225, 48, 108)    # Instagram pink
}

# Output Settings
OUTPUT_DIR = './output'
SLIDES_DIR = f'{OUTPUT_DIR}/slides'
IMAGES_DIR = f'{OUTPUT_DIR}/images'