#!/usr/bin/env python3
"""
Demo script showing multi-language support for YouTube video processing
"""

import os
from youtube_processor import YouTubeProcessor

def demo_multilang_processing():
    """Demonstrate processing videos in different languages"""
    
    # Initialize processor (read API key from environment variable)
    perplexity_api_key = os.environ.get("PERPLEXITY_API_KEY")
    if not perplexity_api_key:
        raise RuntimeError("PERPLEXITY_API_KEY not set in environment. Set it before running this demo.")
    processor = YouTubeProcessor(perplexity_api_key)
    
    # Example YouTube video URL
    video_url = "https://youtu.be/QZsguRbcOBM?si=UAMxIAkp7b66B2of"
    
    # Languages to demonstrate
    languages_to_demo = [
        ("te", "Telugu"),
        ("hi", "Hindi"), 
        ("es", "Spanish"),
        ("fr", "French"),
        ("de", "German"),
        ("it", "Italian"),
        ("ja", "Japanese"),
        ("ko", "Korean"),
        ("zh", "Chinese"),
        ("ar", "Arabic")
    ]
    
    print("🌍 Multi-Language YouTube Video Processing Demo")
    print("=" * 60)
    print(f"Video URL: {video_url}")
    print(f"Supported languages: {len(processor.supported_languages)}")
    print("=" * 60)
    
    # Show all supported languages
    print("\n📋 All Supported Languages:")
    for code, name in sorted(processor.supported_languages.items()):
        print(f"  {code}: {name}")
    
    print("\n🎯 Demo Processing in Different Languages:")
    print("=" * 60)
    
    # Process video in different languages
    for lang_code, lang_name in languages_to_demo:
        print(f"\n🔄 Processing in {lang_name} ({lang_code})...")
        try:
            success = processor.process_video(video_url, lang_code)
            if success:
                print(f"✅ Successfully processed in {lang_name}")
            else:
                print(f"❌ Failed to process in {lang_name}")
        except Exception as e:
            print(f"❌ Error processing in {lang_name}: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Demo completed!")
    print("Check the 'output' directory for generated files.")

def show_usage_examples():
    """Show usage examples for different languages"""
    
    print("\n📖 Usage Examples:")
    print("=" * 60)
    
    examples = [
        ("Telugu", "te", "processor.process_video(url, 'te')"),
        ("Hindi", "hi", "processor.process_video(url, 'hi')"),
        ("Spanish", "es", "processor.process_video(url, 'es')"),
        ("French", "fr", "processor.process_video(url, 'fr')"),
        ("German", "de", "processor.process_video(url, 'de')"),
        ("Italian", "it", "processor.process_video(url, 'it')"),
        ("Japanese", "ja", "processor.process_video(url, 'ja')"),
        ("Korean", "ko", "processor.process_video(url, 'ko')"),
        ("Chinese", "zh", "processor.process_video(url, 'zh')"),
        ("Arabic", "ar", "processor.process_video(url, 'ar')")
    ]
    
    for lang_name, lang_code, code_example in examples:
        print(f"\n{lang_name} ({lang_code}):")
        print(f"  {code_example}")
    
    print("\n" + "=" * 60)
    print("💡 Tips:")
    print("1. Use the CLI (youtube_cli.py) for interactive language selection")
    print("2. All output files include language information in filename")
    print("3. Summaries are generated in the target language")
    print("4. Translation maintains cultural context and appropriateness")

if __name__ == "__main__":
    # Show usage examples
    show_usage_examples()
    
    # Ask user if they want to run the demo
    print("\n" + "=" * 60)
    response = input("Would you like to run the demo? (y/n): ").lower().strip()
    
    if response in ['y', 'yes']:
        demo_multilang_processing()
    else:
        print("Demo skipped. Run this script again to try the demo.")
