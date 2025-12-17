#!/usr/bin/env python3
"""
Interactive YouTube Video Processor CLI
Command-line interface for processing YouTube videos with validation and error handling
"""

import os
import sys
import re
import json
import time
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
import requests

class YouTubeCLI:
    def __init__(self, perplexity_api_key):
        self.perplexity_api_key = perplexity_api_key
        self.base_url = "https://api.perplexity.ai/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.perplexity_api_key}",
            "Content-Type": "application/json"
        }
        self.output_dir = "output"
        self.max_retries = 3
        self.retry_delay = 2
        
        # Comprehensive language support
        self.supported_languages = {
            'en': 'English', 'es': 'Spanish', 'fr': 'French', 'de': 'German', 'it': 'Italian',
            'pt': 'Portuguese', 'ru': 'Russian', 'ja': 'Japanese', 'ko': 'Korean', 'zh': 'Chinese',
            'hi': 'Hindi', 'ar': 'Arabic', 'bn': 'Bengali', 'te': 'Telugu', 'ta': 'Tamil',
            'ml': 'Malayalam', 'kn': 'Kannada', 'gu': 'Gujarati', 'mr': 'Marathi', 'pa': 'Punjabi',
            'or': 'Odia', 'as': 'Assamese', 'ne': 'Nepali', 'si': 'Sinhala', 'my': 'Burmese',
            'th': 'Thai', 'vi': 'Vietnamese', 'id': 'Indonesian', 'ms': 'Malay', 'tl': 'Filipino',
            'tr': 'Turkish', 'fa': 'Persian', 'ur': 'Urdu', 'he': 'Hebrew', 'pl': 'Polish',
            'cs': 'Czech', 'sk': 'Slovak', 'hu': 'Hungarian', 'ro': 'Romanian', 'bg': 'Bulgarian',
            'hr': 'Croatian', 'sr': 'Serbian', 'sl': 'Slovenian', 'et': 'Estonian', 'lv': 'Latvian',
            'lt': 'Lithuanian', 'fi': 'Finnish', 'sv': 'Swedish', 'no': 'Norwegian', 'da': 'Danish',
            'is': 'Icelandic', 'ga': 'Irish', 'cy': 'Welsh', 'eu': 'Basque', 'ca': 'Catalan',
            'gl': 'Galician', 'af': 'Afrikaans', 'sw': 'Swahili', 'am': 'Amharic', 'yo': 'Yoruba',
            'ig': 'Igbo', 'ha': 'Hausa', 'zu': 'Zulu', 'xh': 'Xhosa', 'st': 'Sesotho',
            'uk': 'Ukrainian', 'be': 'Belarusian', 'kk': 'Kazakh', 'ky': 'Kyrgyz', 'uz': 'Uzbek',
            'tg': 'Tajik', 'mn': 'Mongolian', 'ka': 'Georgian', 'hy': 'Armenian', 'az': 'Azerbaijani',
            'sq': 'Albanian', 'mk': 'Macedonian', 'mt': 'Maltese', 'lb': 'Luxembourgish'
        }
    
    def print_banner(self):
        """Print welcome banner"""
        banner = """
╔══════════════════════════════════════════════════════════════╗
║                YouTube Video Processor CLI                   ║
║                                                              ║
║  🎬 Download transcripts • 🔄 Translate • 📝 Summarize      ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(banner)
    
    def validate_youtube_url(self, url):
        """Validate YouTube URL and extract video ID"""
        if not url or not isinstance(url, str):
            return None, "Invalid input: URL must be a non-empty string"
        
        # Remove any extra whitespace
        url = url.strip()
        
        # Check if it's already a video ID (11 characters, alphanumeric)
        if len(url) == 11 and url.isalnum():
            return url, None
        
        # YouTube URL patterns
        youtube_patterns = [
            r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',
            r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})',
            r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})',
            r'(?:https?://)?(?:www\.)?youtube\.com/v/([a-zA-Z0-9_-]{11})'
        ]
        
        for pattern in youtube_patterns:
            match = re.search(pattern, url)
            if match:
                video_id = match.group(1)
                return video_id, None
        
        return None, "Invalid YouTube URL. Please provide a valid YouTube URL or video ID."
    
    def get_user_input(self, prompt, validator=None, max_attempts=3):
        """Get user input with validation and retry logic"""
        for attempt in range(max_attempts):
            try:
                user_input = input(f"\n{prompt}: ").strip()
                
                if not user_input:
                    print("❌ Input cannot be empty. Please try again.")
                    continue
                
                if validator:
                    result, error = validator(user_input)
                    if error:
                        print(f"❌ {error}")
                        if attempt < max_attempts - 1:
                            print(f"   Attempt {attempt + 1}/{max_attempts}")
                        continue
                    return result
                else:
                    return user_input
                    
            except KeyboardInterrupt:
                print("\n\n👋 Operation cancelled by user.")
                sys.exit(0)
            except EOFError:
                print("\n\n👋 Goodbye!")
                sys.exit(0)
        
        print(f"❌ Maximum attempts ({max_attempts}) reached. Exiting.")
        sys.exit(1)
    
    def check_video_availability(self, video_id):
        """Check if video exists and has transcripts"""
        try:
            print(f"🔍 Checking video availability: {video_id}")
            api = YouTubeTranscriptApi()
            transcript_list = api.list(video_id)
            print("✅ Video found and has transcripts available")
            return True, transcript_list
        except TranscriptsDisabled:
            return False, "Transcripts are disabled for this video"
        except NoTranscriptFound:
            return False, "No transcripts found for this video"
        except Exception as e:
            return False, f"Error checking video: {str(e)}"
    
    def get_processing_options(self):
        """Get user preferences for processing"""
        print("\n📋 Processing Options:")
        print("1. Auto-detect language and translate to English")
        print("2. Translate to a specific language")
        print("3. Use any available transcript (no translation)")
        
        choice = self.get_user_input(
            "Choose option (1-3)",
            lambda x: (int(x), None) if x.isdigit() and 1 <= int(x) <= 3 else (None, "Please enter 1, 2, or 3")
        )
        
        if choice == 2:
            print("\n🌍 Available languages:")
            # Show popular languages first
            popular_langs = ['en', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'ko', 'zh', 'hi', 'te', 'ta', 'ar']
            print("Popular languages:")
            for lang in popular_langs:
                if lang in self.supported_languages:
                    print(f"  {lang}: {self.supported_languages[lang]}")
            
            print("\nAll supported languages:")
            for code, name in sorted(self.supported_languages.items()):
                print(f"  {code}: {name}")
            
            target_lang = self.get_user_input(
                "Enter target language code (e.g., te for Telugu, hi for Hindi, es for Spanish)",
                lambda x: (x.lower().strip(), None) if x.lower().strip() in self.supported_languages else (None, f"Language code '{x}' not supported. Please use a valid code from the list above.")
            )
            return choice, target_lang
        else:
            return choice, None
    
    def download_transcript_with_retry(self, video_id, languages=None):
        """Download transcript with retry logic"""
        for attempt in range(self.max_retries):
            try:
                print(f"📥 Downloading transcript (attempt {attempt + 1}/{self.max_retries})...")
                
                api = YouTubeTranscriptApi()
                
                if languages:
                    # Try specified languages
                    for lang in languages:
                        try:
                            transcript = api.fetch(video_id, languages=[lang])
                            print(f"✅ Found transcript in language: {lang}")
                            return transcript, lang, None
                        except NoTranscriptFound:
                            continue
                
                # Try any available transcript (no language preference)
                try:
                    transcript = api.fetch(video_id)
                    print("✅ Found auto-generated or default transcript")
                    return transcript, "unknown", None
                except NoTranscriptFound:
                    # If no transcript found, show available languages and try the first available one
                    try:
                        transcript_list = api.list(video_id)
                        available_languages = []
                        
                        # Try to find any available transcript
                        try:
                            # Try generated transcripts first
                            gen_transcript = transcript_list.find_generated_transcript(['ta', 'en', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'ko', 'zh', 'hi', 'ar'])
                            available_languages.append(gen_transcript.language_code)
                            print(f"📋 Found generated transcript in: {gen_transcript.language_code}")
                            transcript = api.fetch(video_id, languages=[gen_transcript.language_code])
                            print(f"✅ Using transcript in language: {gen_transcript.language_code}")
                            return transcript, gen_transcript.language_code, None
                        except NoTranscriptFound:
                            pass
                        
                        try:
                            # Try manually created transcripts
                            manual_transcript = transcript_list.find_manually_created_transcript(['ta', 'en', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'ko', 'zh', 'hi', 'ar'])
                            available_languages.append(manual_transcript.language_code)
                            print(f"📋 Found manual transcript in: {manual_transcript.language_code}")
                            transcript = api.fetch(video_id, languages=[manual_transcript.language_code])
                            print(f"✅ Using transcript in language: {manual_transcript.language_code}")
                            return transcript, manual_transcript.language_code, None
                        except NoTranscriptFound:
                            pass
                        
                        return None, None, "No transcripts available for this video"
                    except Exception as list_error:
                        return None, None, f"Could not list available transcripts: {str(list_error)}"
                
            except Exception as e:
                error_msg = f"Attempt {attempt + 1} failed: {str(e)}"
                print(f"❌ {error_msg}")
                
                if attempt < self.max_retries - 1:
                    print(f"⏳ Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    return None, None, f"Failed after {self.max_retries} attempts: {str(e)}"
        
        return None, None, "Maximum retry attempts exceeded"
    
    def translate_to_language_with_retry(self, text, target_language="en", source_language=None):
        """Translate text to specified language with retry logic"""
        target_lang_name = self.supported_languages.get(target_language, target_language)
        
        # If source and target languages are the same, skip translation
        if source_language and source_language == target_language:
            print(f"✅ Text is already in {target_lang_name}, skipping translation")
            return text, None
        
        for attempt in range(self.max_retries):
            try:
                print(f"🔄 Translating to {target_lang_name} (attempt {attempt + 1}/{self.max_retries})...")
                
                prompt = f"""Please translate the following text to {target_lang_name}. 
                If the text is already in {target_lang_name}, return it as-is.
                Maintain the original meaning and context.
                Ensure the translation is natural and culturally appropriate.
                
                Text to translate:
                {text}"""
                
                payload = {
                    "model": "sonar",
                    "messages": [
                        {
                            "role": "system",
                            "content": f"You are a professional translator. Translate the given text to {target_lang_name} while maintaining accuracy, context, and cultural appropriateness."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "max_tokens": 4000,
                    "temperature": 0.3,
                    "top_p": 0.9,
                    "stream": False
                }
                
                response = requests.post(self.base_url, headers=self.headers, json=payload, timeout=60)
                
                if response.status_code == 200:
                    result = response.json()
                    if 'choices' in result and len(result['choices']) > 0:
                        translated_text = result['choices'][0]['message']['content']
                        print("✅ Translation completed")
                        return translated_text, None
                    else:
                        error_msg = "No response content from translation API"
                else:
                    error_msg = f"Translation API request failed with status {response.status_code}"
                
                print(f"❌ {error_msg}")
                if attempt < self.max_retries - 1:
                    print(f"⏳ Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    return text, f"Translation failed after {self.max_retries} attempts: {error_msg}"
                    
            except Exception as e:
                error_msg = f"Translation error: {str(e)}"
                print(f"❌ {error_msg}")
                if attempt < self.max_retries - 1:
                    print(f"⏳ Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    return text, f"Translation failed after {self.max_retries} attempts: {error_msg}"
        
        return text, "Maximum retry attempts exceeded"
    
    def generate_summary_with_retry(self, text, language="en"):
        """Generate summary with retry logic"""
        lang_name = self.supported_languages.get(language, language)
        for attempt in range(self.max_retries):
            try:
                print(f"🤖 Generating summary in {lang_name} (attempt {attempt + 1}/{self.max_retries})...")
                
                prompt = f"""Please analyze the following transcript and create a comprehensive markdown summary in {lang_name}. 
                The summary should include:
                
                1. **Title** - A descriptive title for the content
                2. **Overview** - Brief summary of the main topic
                3. **Key Points** - Bullet points of the main ideas discussed
                4. **Important Details** - Specific information, facts, or insights
                5. **Conclusion** - Summary of conclusions or takeaways
                
                Format the response in proper markdown with clear headings and structure.
                Make it informative and well-organized.
                Write everything in {lang_name} language.
                
                Transcript to analyze:
                {text}"""
                
                payload = {
                    "model": "sonar",
                    "messages": [
                        {
                            "role": "system",
                            "content": f"You are an expert content analyst and summarizer. Create comprehensive, well-structured markdown summaries in {lang_name} that capture the essence and key information from transcripts."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "max_tokens": 4000,
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "stream": False
                }
                
                response = requests.post(self.base_url, headers=self.headers, json=payload, timeout=60)
                
                if response.status_code == 200:
                    result = response.json()
                    if 'choices' in result and len(result['choices']) > 0:
                        summary = result['choices'][0]['message']['content']
                        print("✅ Summary generated successfully")
                        return summary, None
                    else:
                        error_msg = "No response content from summary API"
                else:
                    error_msg = f"Summary API request failed with status {response.status_code}"
                
                print(f"❌ {error_msg}")
                if attempt < self.max_retries - 1:
                    print(f"⏳ Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    return None, f"Summary generation failed after {self.max_retries} attempts: {error_msg}"
                    
            except Exception as e:
                error_msg = f"Summary generation error: {str(e)}"
                print(f"❌ {error_msg}")
                if attempt < self.max_retries - 1:
                    print(f"⏳ Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    return None, f"Summary generation failed after {self.max_retries} attempts: {error_msg}"
        
        return None, "Maximum retry attempts exceeded"
    
    def save_markdown(self, content, video_id, language="en"):
        """Save content to markdown file with error handling"""
        try:
            # Create output directory
            if not os.path.exists(self.output_dir):
                os.makedirs(self.output_dir)
                print(f"📁 Created directory: {self.output_dir}")
            
            # Generate filename with timestamp and language
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            lang_name = self.supported_languages.get(language, language)
            filename = f"{video_id}_{timestamp}_{language}_{lang_name}_summary.md"
            filepath = os.path.join(self.output_dir, filename)
            
            # Add metadata header
            markdown_content = f"""# YouTube Video Summary

**Video ID:** {video_id}  
**Language:** {lang_name} ({language})  
**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Source URL:** https://youtu.be/{video_id}  
**Processor:** YouTube CLI v1.0

---

{content}
"""
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            
            print(f"✅ Markdown file saved: {filepath}")
            return filepath, None
            
        except Exception as e:
            return None, f"Error saving markdown file: {str(e)}"
    
    def process_video_interactive(self):
        """Main interactive processing pipeline"""
        self.print_banner()
        
        print("🎯 Welcome to the YouTube Video Processor!")
        print("This tool will help you download, translate, and summarize YouTube videos.")
        
        # Get YouTube URL
        url = self.get_user_input(
            "Enter YouTube URL or Video ID",
            self.validate_youtube_url
        )
        
        # Check video availability
        available, result = self.check_video_availability(url)
        if not available:
            print(f"❌ {result}")
            return False
        
        # Get processing options
        option, target_language = self.get_processing_options()
        
        # Determine target language
        if option == 1:  # Auto-detect and translate to English
            target_language = "en"
        elif option == 2:  # User specified language
            pass  # target_language already set
        else:  # No translation
            target_language = "en"  # Default for summary generation
        
        lang_name = self.supported_languages.get(target_language, target_language)
        print(f"\n🚀 Starting processing pipeline for video: {url}")
        print(f"🎯 Target language: {lang_name}")
        print("=" * 60)
        
        # Download transcript
        transcript, source_language, error = self.download_transcript_with_retry(url)
        if not transcript:
            print(f"❌ Failed to download transcript: {error}")
            return False
        
        # Combine transcript segments
        full_text = ""
        for entry in transcript:
            full_text += entry.text + " "
        full_text = full_text.strip()
        
        print(f"📊 Total transcript length: {len(full_text)} characters")
        if source_language and source_language != "unknown":
            source_lang_name = self.supported_languages.get(source_language, source_language)
            print(f"📝 Source transcript language: {source_lang_name}")
        
        # Translate if needed
        if option in [1, 2]:  # Auto-detect or specified languages
            translated_text, error = self.translate_to_language_with_retry(full_text, target_language, source_language)
            if error:
                print(f"⚠️  Translation warning: {error}")
                print("   Proceeding with original text...")
            text_to_summarize = translated_text
        else:
            text_to_summarize = full_text
        
        # Generate summary
        summary, error = self.generate_summary_with_retry(text_to_summarize, target_language)
        if not summary:
            print(f"❌ Failed to generate summary: {error}")
            return False
        
        # Save markdown
        output_file, error = self.save_markdown(summary, url, target_language)
        if not output_file:
            print(f"❌ Failed to save file: {error}")
            return False
        
        print("=" * 60)
        print("🎉 Processing completed successfully!")
        print(f"📄 Output file: {output_file}")
        
        # Ask if user wants to process another video
        another = self.get_user_input(
            "Would you like to process another video? (y/n)",
            lambda x: (x.lower(), None) if x.lower() in ['y', 'n', 'yes', 'no'] else (None, "Please enter 'y' or 'n'")
        )
        
        if another in ['y', 'yes']:
            return self.process_video_interactive()
        else:
            print("\n👋 Thank you for using YouTube Video Processor!")
            return True

def main():
    """Main entry point"""
    # Perplexity API key: read from environment variable for security
    perplexity_api_key = os.environ.get("PERPLEXITY_API_KEY")
    if not perplexity_api_key:
        # For interactive runs, allow prompting the user for the key if not set
        perplexity_api_key = input("Enter PERPLEXITY_API_KEY (or set PERPLEXITY_API_KEY environment variable): ").strip()
        if not perplexity_api_key:
            print("Error: PERPLEXITY_API_KEY is required. Set the environment variable and retry.")
            sys.exit(1)
    
    try:
        cli = YouTubeCLI(perplexity_api_key)
        cli.process_video_interactive()
    except KeyboardInterrupt:
        print("\n\n👋 Operation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
