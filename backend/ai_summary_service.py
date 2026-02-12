"""
AI Summary Service - Working Version
Uses google.generativeai SDK with correct model names
"""

import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold
import os
from pathlib import Path
import json
import hashlib

class AISummaryService:
    """Service to generate AI-powered summaries using Gemini API"""
    
    def __init__(self, api_key="AIzaSyCPAoedCa7dFInzuV4Qg4fFHzpYUdKSWDo"):
        print("🤖 Initializing AI Summary Service...")
        
        # Configure the API
        genai.configure(api_key=api_key)
        
        # Use the best available model for your API key
        # Based on test results: models/gemini-2.5-flash is available and recommended
        self.model_name = 'models/gemini-2.5-flash'  # Fast, efficient, and newest
        
        print(f"✅ Using model: {self.model_name}")
        
        # Initialize the model
        self.model = genai.GenerativeModel(self.model_name)
        
        # Cache for AI summaries
        self.summary_cache_file = os.path.join(os.path.dirname(__file__), 'ai_summary_cache.json')
        self.summary_cache = self._load_summary_cache()
    
    def _load_summary_cache(self):
        """Load cached AI summaries"""
        if os.path.exists(self.summary_cache_file):
            try:
                with open(self.summary_cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading summary cache: {e}")
                return {}
        return {}
    
    def _save_summary_cache(self):
        """Save AI summaries to cache"""
        try:
            with open(self.summary_cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.summary_cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️  Error saving summary cache: {e}")
    
    def _get_content_hash(self, content):
        """Generate hash of content for cache key"""
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def generate_summary(self, file_content, filename, max_content_length=8000):
        """
        Generate AI summary for file content using Gemini
        
        Args:
            file_content: Full text content of the file
            filename: Name of the file for context
            max_content_length: Maximum characters to send to API
        
        Returns:
            dict with 'summary' and 'preview' keys
        """
        if not file_content or not file_content.strip():
            return {
                'summary': 'No content available to summarize.',
                'preview': ''
            }
        
        # Check cache first
        content_hash = self._get_content_hash(file_content[:max_content_length])
        cache_key = f"{filename}_{content_hash}"
        
        if cache_key in self.summary_cache:
            print(f"✅ Using cached summary for {filename}")
            return self.summary_cache[cache_key]
        
        # Truncate content if too long
        truncated_content = file_content[:max_content_length]
        if len(file_content) > max_content_length:
            truncated_content += "\n\n[... content truncated ...]"
        
        # Create preview (first 300 characters)
        preview = file_content[:300].replace('\n', ' ').strip()
        if len(file_content) > 300:
            preview += "..."
        
        # Construct prompt for Gemini
        prompt = f"""You are a helpful assistant that summarizes document content.

Filename: {filename}

Document Content:
{truncated_content}

Please provide a clear, concise summary of this document in 3-5 sentences. Focus on:
1. The main topic or subject matter
2. Key points or important information  
3. The purpose or type of document (if identifiable)

Provide ONLY the summary, no additional commentary."""
        
        try:
            print(f"🤖 Generating AI summary for {filename}...")
            
            # Generate content with safety settings
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,  # Lower temperature for more focused summaries
                    max_output_tokens=500,  # Increased token limit for complete summaries
                ),
                safety_settings={
                    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
                }
            )
            
            # Get the full text from the response
            # Make sure we're getting all parts of the response
            if hasattr(response, 'text'):
                ai_summary = response.text.strip()
            elif hasattr(response, 'parts'):
                ai_summary = ''.join(part.text for part in response.parts if hasattr(part, 'text')).strip()
            else:
                ai_summary = str(response).strip()
            
            print(f"✅ Generated AI summary for {filename} ({len(ai_summary)} characters)")
            print(f"📝 Summary: {ai_summary[:100]}...")
            
            # Prepare result
            result = {
                'summary': ai_summary,
                'preview': preview
            }
            
            # Cache the result
            self.summary_cache[cache_key] = result
            self._save_summary_cache()
            
            return result
            
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Error generating AI summary for {filename}: {error_msg}")
            
            # Check if it's a content filtering issue
            if "block" in error_msg.lower() or "safety" in error_msg.lower():
                ai_summary = f"This document could not be summarized due to content safety filters. The file '{filename}' contains content that was flagged by the AI safety system."
            else:
                ai_summary = f"Unable to generate AI summary for this document. The file appears to contain information about: {filename.replace('.txt', '').replace('.pdf', '').replace('_', ' ')}. Please check the content preview for details."
            
            # Return fallback with preview
            return {
                'summary': ai_summary,
                'preview': preview
            }
    
    def generate_batch_summaries(self, file_contents_dict, max_concurrent=5):
        """
        Generate summaries for multiple files
        
        Args:
            file_contents_dict: Dict of {filepath: content}
        
        Returns:
            Dict of {filepath: {'summary': str, 'preview': str}}
        """
        results = {}
        
        print(f"\n🤖 Generating AI summaries for {len(file_contents_dict)} files...")
        
        for filepath, content in file_contents_dict.items():
            filename = os.path.basename(filepath)
            results[filepath] = self.generate_summary(content, filename)
        
        print(f"✅ Completed AI summary generation for {len(results)} files\n")
        
        return results
    
    def clear_cache(self):
        """Clear the summary cache"""
        self.summary_cache = {}
        self._save_summary_cache()
        print("🗑️  AI summary cache cleared")
    
    def get_cached_summary(self, filename, content):
        """Get cached summary if available"""
        content_hash = self._get_content_hash(content[:8000])
        cache_key = f"{filename}_{content_hash}"
        
        return self.summary_cache.get(cache_key)