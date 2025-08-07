#!/usr/bin/env python3
"""
Validate the Instagram Content Creator project structure
"""

import os
import sys

def check_file_exists(filename, description):
    """Check if a file exists and report status."""
    if os.path.exists(filename):
        print(f"✅ {description}: {filename}")
        return True
    else:
        print(f"❌ Missing {description}: {filename}")
        return False

def check_module_syntax(filename):
    """Check if a Python module has valid syntax."""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            code = f.read()
        compile(code, filename, 'exec')
        print(f"✅ Syntax valid: {filename}")
        return True
    except SyntaxError as e:
        print(f"❌ Syntax error in {filename}: {e}")
        return False
    except Exception as e:
        print(f"⚠️ Could not check {filename}: {e}")
        return False

def main():
    """Validate the project structure."""
    
    print("🔍 Instagram Content Creator - Project Validation\n")
    
    # Core files to check
    core_files = [
        ("requirements.txt", "Requirements file"),
        ("config.py", "Configuration module"),
        ("llm_client.py", "LLM client module"),
        ("article_extractor.py", "Article extractor module"),
        ("content_summarizer.py", "Content summarizer module"),
        ("image_prompt_generator.py", "Image prompt generator module"),
        ("image_generator.py", "Image generator module"),
        ("slide_designer.py", "Slide designer module"),
        ("instagram_content_creator.py", "Main orchestrator module"),
        ("example_usage.py", "Example usage script"),
        ("SETUP_GUIDE.md", "Setup guide"),
        (".env.example", "Environment template"),
        ("README.md", "Documentation"),
    ]
    
    # Check all files exist
    print("📁 Checking file structure:")
    all_files_exist = True
    for filename, description in core_files:
        if not check_file_exists(filename, description):
            all_files_exist = False
    
    print()
    
    # Check Python syntax for modules
    python_modules = [
        "config.py",
        "llm_client.py",
        "article_extractor.py", 
        "content_summarizer.py",
        "image_prompt_generator.py",
        "image_generator.py",
        "slide_designer.py",
        "instagram_content_creator.py",
        "example_usage.py",
    ]
    
    print("🐍 Checking Python syntax:")
    all_syntax_valid = True
    for module in python_modules:
        if os.path.exists(module):
            if not check_module_syntax(module):
                all_syntax_valid = False
    
    print()
    
    # Check requirements content
    print("📦 Checking requirements:")
    if os.path.exists("requirements.txt"):
        with open("requirements.txt", 'r') as f:
            requirements = f.read()
        
        required_packages = [
            "requests", "beautifulsoup4", "lxml", "openai", 
            "Pillow", "python-dotenv"
        ]
        
        for package in required_packages:
            if package in requirements:
                print(f"✅ Required package: {package}")
            else:
                print(f"❌ Missing package: {package}")
    
    print()
    
    # Summary
    if all_files_exist and all_syntax_valid:
        print("🎉 Project structure validation passed!")
        print("\n📋 Next steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Set up .env file with your OpenAI API key")
        print("3. Run: python instagram_content_creator.py <article_url>")
    else:
        print("❌ Project structure validation failed!")
        print("Please fix the issues above before using the tool.")
    
    print(f"\n📊 Summary:")
    print(f"Files: {len([f for f, _ in core_files if os.path.exists(f)])}/{len(core_files)}")
    print(f"Syntax: {'✅ Valid' if all_syntax_valid else '❌ Issues found'}")

if __name__ == "__main__":
    main()