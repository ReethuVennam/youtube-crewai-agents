#!/usr/bin/env python3
"""
YouTube Video Processor
Downloads YouTube video transcript, translates to English, and generates markdown summary
"""

import os
import sys
import json
import requests
from pathlib import Path
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
from urllib.parse import urlparse, parse_qs

class YouTubeProcessor:
    def __init__(self, perplexity_api_key):
        self.perplexity_api_key = perplexity_api_key
        self.base_url = "https://api.perplexity.ai/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.perplexity_api_key}",
            "Content-Type": "application/json"
        }
    
    def extract_video_id(self, url_or_id):
        """Extract video ID from YouTube URL or return ID if already provided"""
        if len(url_or_id) == 11 and url_or_id.isalnum():
            return url_or_id
        
        # Parse YouTube URL
        parsed_url = urlparse(url_or_id)
        
        if 'youtube.com' in parsed_url.netloc:
            return parse_qs(parsed_url.query).get('v', [None])[0]
        elif 'youtu.be' in parsed_url.netloc:
            return parsed_url.path[1:]
        
        return None
    
    def download_transcript(self, video_id):
        """Download transcript from YouTube video"""
        try:
            print(f"🎬 Processing video ID: {video_id}")
            
            # Initialize the API
            api = YouTubeTranscriptApi()
            
            # List available transcripts
            transcript_list = api.list(video_id)
            print(f"📋 Available transcripts: {transcript_list}")
            
            # Try to get transcript in preferred languages
            transcript = None
            language_codes = ['en', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'ko', 'zh', 'hi']
            
            for lang in language_codes:
                try:
                    transcript = api.fetch(video_id, languages=[lang])
                    print(f"✅ Found transcript in language: {lang}")
                    break
                except NoTranscriptFound:
                    continue
            
            if not transcript:
                # Get any available transcript
                try:
                    transcript = api.fetch(video_id)
                    print("✅ Found auto-generated or default transcript")
                except NoTranscriptFound:
                    print("❌ No transcript found for this video")
                    return None
            
            # Combine all segments into single text
            full_text = ""
            for entry in transcript:
                full_text += entry.text + " "
            
            print(f"📊 Total transcript length: {len(full_text)} characters")
            return full_text.strip()
            
        except TranscriptsDisabled:
            print("❌ Transcripts are disabled for this video")
            return None
        except NoTranscriptFound:
            print("❌ No transcript found for this video")
            return None
        except Exception as e:
            print(f"❌ Error downloading transcript: {str(e)}")
            return None
    
    def translate_to_english(self, text, source_language="auto"):
        """Translate text to English using Perplexity API"""
        try:
            print("🔄 Translating to English...")
            
            prompt = f"""Please translate the following text to English. 
            If the text is already in English, return it as-is.
            Maintain the original meaning and context.
            
            Text to translate:
            {text}"""
            
            payload = {
                "model": "sonar",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a professional translator. Translate the given text to English while maintaining accuracy and context."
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
                    return translated_text
                else:
                    print("❌ Error: No response content from translation API")
                    return text  # Return original text if translation fails
            else:
                print(f"❌ Error: Translation API request failed with status {response.status_code}")
                return text  # Return original text if translation fails
                
        except Exception as e:
            print(f"❌ Error during translation: {e}")
            return text  # Return original text if translation fails
    
    def generate_summary(self, text):
        """Generate markdown summary using Perplexity API"""
        try:
            print("🤖 Generating summary...")
            
            prompt = f"""Please analyze the following transcript and create a comprehensive markdown summary. 
            The summary should include:
            
            1. **Title** - A descriptive title for the content
            2. **Overview** - Brief summary of the main topic
            3. **Key Points** - Bullet points of the main ideas discussed
            4. **Important Details** - Specific information, facts, or insights
            5. **Conclusion** - Summary of conclusions or takeaways
            
            Format the response in proper markdown with clear headings and structure.
            Make it informative and well-organized.
            
            Transcript to analyze:
            {text}"""
            
            payload = {
                "model": "sonar",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert content analyst and summarizer. Create comprehensive, well-structured markdown summaries that capture the essence and key information from transcripts."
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
                    return summary
                else:
                    print("❌ Error: No response content from summary API")
                    return None
            else:
                print(f"❌ Error: Summary API request failed with status {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error generating summary: {e}")
            return None
    
    def save_markdown(self, content, video_id, output_dir="output"):
        """Save content to markdown file"""
        try:
            # Create output directory
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
                print(f"📁 Created directory: {output_dir}")
            
            # Generate filename
            filename = f"{video_id}_summary.md"
            filepath = os.path.join(output_dir, filename)
            
            # Add metadata header
            markdown_content = f"""# YouTube Video Summary

**Video ID:** {video_id}  
**Generated:** {os.path.basename(__file__)}  
**Source URL:** https://youtu.be/{video_id}

---

{content}
"""
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            
            print(f"✅ Markdown file saved: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"❌ Error saving markdown file: {e}")
            return None
    
    def process_video(self, url):
        """Main processing pipeline"""
        print("🚀 Starting YouTube video processing pipeline")
        print("=" * 60)
        
        # Step 1: Extract video ID
        video_id = self.extract_video_id(url)
        if not video_id:
            print("❌ Invalid YouTube URL or video ID")
            return False
        
        # Step 2: Download transcript
        transcript = self.download_transcript(video_id)
        if not transcript:
            return False
        
        # Step 3: Translate to English
        english_transcript = self.translate_to_english(transcript)
        
        # Step 4: Generate summary
        summary = self.generate_summary(english_transcript)
        if not summary:
            return False
        
        # Step 5: Save as markdown
        output_file = self.save_markdown(summary, video_id)
        if not output_file:
            return False
        
        print("=" * 60)
        print("🎉 Processing completed successfully!")
        print(f"📄 Output file: {output_file}")
        return True

def main():
    # YouTube URL and Perplexity API key
    url = "https://youtu.be/QZsguRbcOBM?si=UAMxIAkp7b66B2of"
    perplexity_api_key = "REDACTED_PERPLEXITY_KEY"
    
    # Initialize processor
    processor = YouTubeProcessor(perplexity_api_key)
    
    # Process the video
    success = processor.process_video(url)
    
    if not success:
        print("❌ Processing failed")
        sys.exit(1)

if __name__ == "__main__":
    main()
