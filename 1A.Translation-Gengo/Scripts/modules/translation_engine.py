#!/usr/bin/env python3
"""
Translation Engine Module
Handles translation using multiple AI services with fallback mechanisms
"""

import asyncio
import aiohttp
import json
import re
from typing import Dict, List, Optional, Tuple
from loguru import logger
import deepl
import openai
from anthropic import Anthropic
from langdetect import detect, LangDetectException

class TranslationEngine:
    """Advanced translation engine with multiple AI providers"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.deepl_client = None
        self.openai_client = None
        self.anthropic_client = None
        self.session = None
        
        # Translation providers in order of preference
        self.providers = ["deepl", "openai", "anthropic"]
        
        # Idiom and context patterns
        self.idiom_patterns = self.load_idiom_patterns()
        self.context_rules = self.load_context_rules()
        
    def load_idiom_patterns(self) -> Dict[str, List[str]]:
        """Load idiom patterns for better translation"""
        return {
            "en": [
                r"break the ice", r"hit the nail on the head", r"piece of cake",
                r"cost an arm and a leg", r"let the cat out of the bag",
                r"once in a blue moon", r"the ball is in your court",
                r"burn the midnight oil", r"it's raining cats and dogs"
            ],
            "zh-CN": [
                r"破冰", r"一针见血", r"小菜一碟",
                r"代价高昂", r"泄露秘密",
                r"千载难逢", r"轮到你做决定",
                r"挑灯夜战", r"倾盆大雨"
            ]
        }
    
    def load_context_rules(self) -> Dict[str, Dict]:
        """Load context-aware translation rules"""
        return {
            "business": {
                "keywords": ["meeting", "contract", "proposal", "budget", "revenue"],
                "tone": "formal",
                "style": "professional"
            },
            "technical": {
                "keywords": ["software", "hardware", "algorithm", "database", "API"],
                "tone": "precise",
                "style": "technical"
            },
            "casual": {
                "keywords": ["hello", "thanks", "please", "sorry", "goodbye"],
                "tone": "friendly",
                "style": "conversational"
            }
        }
    
    async def initialize(self):
        """Initialize translation clients"""
        logger.info("Initializing translation engine...")
        
        # Initialize DeepL
        if self.config["apis"]["deepl"]["api_key"] != "YOUR_DEEPL_API_KEY_HERE":
            try:
                self.deepl_client = deepl.Translator(self.config["apis"]["deepl"]["api_key"])
                logger.info("✓ DeepL client initialized")
            except Exception as e:
                logger.warning(f"DeepL initialization failed: {e}")
        
        # Initialize OpenAI
        if self.config["apis"]["openai"]["api_key"] != "YOUR_OPENAI_API_KEY_HERE":
            try:
                openai.api_key = self.config["apis"]["openai"]["api_key"]
                self.openai_client = openai
                logger.info("✓ OpenAI client initialized")
            except Exception as e:
                logger.warning(f"OpenAI initialization failed: {e}")
        
        # Initialize Anthropic
        if self.config["apis"]["anthropic"]["api_key"] != "YOUR_ANTHROPIC_API_KEY_HERE":
            try:
                self.anthropic_client = Anthropic(
                    api_key=self.config["apis"]["anthropic"]["api_key"]
                )
                logger.info("✓ Anthropic client initialized")
            except Exception as e:
                logger.warning(f"Anthropic initialization failed: {e}")
        
        # Initialize HTTP session
        self.session = aiohttp.ClientSession()
        
        logger.info("Translation engine initialized")
    
    async def preprocess_content(self, content: str, source_language: str) -> str:
        """Pre-process content before translation"""
        logger.debug("Pre-processing content...")
        
        # Detect language if not specified
        if not source_language or source_language == "auto":
            try:
                detected_lang = detect(content)
                source_language = detected_lang
                logger.info(f"Detected language: {detected_lang}")
            except LangDetectException:
                logger.warning("Could not detect language, using default")
                source_language = "en"
        
        # Clean and normalize content
        processed_content = self.clean_content(content)
        
        # Identify context and style
        context = self.identify_context(processed_content)
        logger.debug(f"Identified context: {context}")
        
        # Handle special formatting
        processed_content = self.preserve_formatting(processed_content)
        
        return processed_content
    
    def clean_content(self, content: str) -> str:
        """Clean and normalize content"""
        # Remove excessive whitespace
        content = re.sub(r'\s+', ' ', content)
        
        # Normalize quotes
        content = re.sub(r'[""''`]', '"', content)
        
        # Fix common encoding issues
        content = content.replace('â€™', "'").replace('â€œ', '"').replace('â€', '"')
        
        return content.strip()
    
    def identify_context(self, content: str) -> str:
        """Identify content context for better translation"""
        content_lower = content.lower()
        
        for context, rules in self.context_rules.items():
            keyword_count = sum(1 for keyword in rules["keywords"] 
                              if keyword in content_lower)
            if keyword_count >= 2:  # Threshold for context identification
                return context
        
        return "general"
    
    def preserve_formatting(self, content: str) -> str:
        """Preserve important formatting elements"""
        # Mark placeholders for special elements
        content = re.sub(r'<([^>]+)>', r'<PLACEHOLDER_TAG_\1>', content)
        content = re.sub(r'\[([^\]]+)\]', r'<PLACEHOLDER_BRACKET_\1>', content)
        content = re.sub(r'\{([^}]+)\}', r'<PLACEHOLDER_BRACE_\1>', content)
        
        return content
    
    def restore_formatting(self, content: str) -> str:
        """Restore formatting elements after translation"""
        content = re.sub(r'<PLACEHOLDER_TAG_([^>]+)>', r'<\1>', content)
        content = re.sub(r'<PLACEHOLDER_BRACKET_([^>]+)>', r'[\1]', content)
        content = re.sub(r'<PLACEHOLDER_BRACE_([^>]+)>', r'{\1}', content)
        
        return content
    
    async def translate_content(self, content: str, source_language: str, target_language: str) -> str:
        """Translate content using the best available provider"""
        logger.info(f"Translating from {source_language} to {target_language}")
        
        # Try providers in order of preference
        for provider in self.providers:
            try:
                if provider == "deepl" and self.deepl_client:
                    result = await self.translate_with_deepl(content, source_language, target_language)
                elif provider == "openai" and self.openai_client:
                    result = await self.translate_with_openai(content, source_language, target_language)
                elif provider == "anthropic" and self.anthropic_client:
                    result = await self.translate_with_anthropic(content, source_language, target_language)
                else:
                    continue
                
                if result:
                    # Restore formatting
                    result = self.restore_formatting(result)
                    logger.info(f"Translation completed using {provider}")
                    return result
                    
            except Exception as e:
                logger.warning(f"Translation failed with {provider}: {e}")
                continue
        
        logger.error("All translation providers failed")
        return content  # Return original content as fallback
    
    async def translate_with_deepl(self, content: str, source_language: str, target_language: str) -> str:
        """Translate using DeepL API"""
        try:
            # Convert language codes
            deepl_source = self.convert_to_deepl_lang(source_language)
            deepl_target = self.convert_to_deepl_lang(target_language)
            
            # Split content into chunks if too long
            chunks = self.split_content(content, max_length=5000)
            translated_chunks = []
            
            for chunk in chunks:
                result = self.deepl_client.translate_text(
                    chunk,
                    source_lang=deepl_source,
                    target_lang=deepl_target,
                    formality="prefer_more" if self.config["translation"].get("formal_tone", False) else "default"
                )
                translated_chunks.append(result.text)
            
            return " ".join(translated_chunks)
            
        except Exception as e:
            logger.error(f"DeepL translation error: {e}")
            return None
    
    async def translate_with_openai(self, content: str, source_language: str, target_language: str) -> str:
        """Translate using OpenAI API"""
        try:
            # Create translation prompt
            prompt = self.create_translation_prompt(content, source_language, target_language)
            
            response = await self.openai_client.ChatCompletion.acreate(
                model=self.config["apis"]["openai"]["model"],
                messages=[
                    {"role": "system", "content": "You are a professional translator with expertise in multiple languages."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config["apis"]["openai"]["max_tokens"],
                temperature=self.config["apis"]["openai"]["temperature"]
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"OpenAI translation error: {e}")
            return None
    
    async def translate_with_anthropic(self, content: str, source_language: str, target_language: str) -> str:
        """Translate using Anthropic API"""
        try:
            prompt = self.create_translation_prompt(content, source_language, target_language)
            
            response = await self.anthropic_client.messages.create(
                model=self.config["apis"]["anthropic"]["model"],
                max_tokens=self.config["apis"]["anthropic"]["max_tokens"],
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            return response.content[0].text.strip()
            
        except Exception as e:
            logger.error(f"Anthropic translation error: {e}")
            return None
    
    def create_translation_prompt(self, content: str, source_language: str, target_language: str) -> str:
        """Create a detailed translation prompt"""
        language_names = {
            "en": "English",
            "zh-CN": "Simplified Chinese",
            "zh-TW": "Traditional Chinese",
            "ja": "Japanese",
            "ko": "Korean",
            "es": "Spanish",
            "fr": "French",
            "de": "German",
            "it": "Italian",
            "pt": "Portuguese",
            "ru": "Russian"
        }
        
        source_name = language_names.get(source_language, source_language)
        target_name = language_names.get(target_language, target_language)
        
        prompt = f"""Translate the following text from {source_name} to {target_name}.

Instructions:
1. Maintain the original meaning and tone
2. Translate idioms based on their meaning, not literally
3. Preserve formatting and structure
4. Use natural, fluent language
5. If the text contains technical terms, use appropriate terminology
6. Maintain cultural context and nuances

Text to translate:
{content}

Translation:"""
        
        return prompt
    
    def convert_to_deepl_lang(self, lang_code: str) -> str:
        """Convert language code to DeepL format"""
        deepl_mapping = {
            "en": "EN",
            "zh-CN": "ZH",
            "zh-TW": "ZH",
            "ja": "JA",
            "ko": "KO",
            "es": "ES",
            "fr": "FR",
            "de": "DE",
            "it": "IT",
            "pt": "PT",
            "ru": "RU"
        }
        return deepl_mapping.get(lang_code, "EN")
    
    def split_content(self, content: str, max_length: int = 5000) -> List[str]:
        """Split content into manageable chunks"""
        if len(content) <= max_length:
            return [content]
        
        chunks = []
        sentences = re.split(r'(?<=[.!?])\s+', content)
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk + sentence) <= max_length:
                current_chunk += sentence + " "
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence + " "
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    async def postprocess_content(self, content: str, target_language: str) -> str:
        """Post-process translated content"""
        logger.debug("Post-processing translation...")
        
        # Apply language-specific post-processing
        if target_language == "zh-CN":
            content = self.postprocess_chinese(content)
        elif target_language == "ja":
            content = self.postprocess_japanese(content)
        elif target_language == "ko":
            content = self.postprocess_korean(content)
        
        # General post-processing
        content = self.fix_common_issues(content)
        content = self.optimize_readability(content)
        
        return content
    
    def postprocess_chinese(self, content: str) -> str:
        """Post-process Chinese translations"""
        # Fix common spacing issues
        content = re.sub(r'([。，！？；：])', r'\1 ', content)
        content = re.sub(r'\s+', ' ', content)
        
        # Fix punctuation
        content = content.replace('，', '，').replace('。', '。')
        
        return content.strip()
    
    def postprocess_japanese(self, content: str) -> str:
        """Post-process Japanese translations"""
        # Ensure proper spacing around particles
        content = re.sub(r'([はがをにでとからまで])([^、。！？\s])', r'\1 \2', content)
        
        return content.strip()
    
    def postprocess_korean(self, content: str) -> str:
        """Post-process Korean translations"""
        # Fix spacing around particles
        content = re.sub(r'([은는이가을를에서로부터까지])([^,.!?\s])', r'\1 \2', content)
        
        return content.strip()
    
    def fix_common_issues(self, content: str) -> str:
        """Fix common translation issues"""
        # Fix double spaces
        content = re.sub(r'\s+', ' ', content)
        
        # Fix punctuation spacing
        content = re.sub(r'\s+([,.!?;:])', r'\1', content)
        
        # Fix capitalization
        content = self.fix_capitalization(content)
        
        return content.strip()
    
    def fix_capitalization(self, content: str) -> str:
        """Fix capitalization issues"""
        # Capitalize first letter of sentences
        sentences = re.split(r'(?<=[.!?])\s+', content)
        fixed_sentences = []
        
        for sentence in sentences:
            if sentence.strip():
                sentence = sentence.strip()
                sentence = sentence[0].upper() + sentence[1:] if len(sentence) > 1 else sentence.upper()
                fixed_sentences.append(sentence)
        
        return '. '.join(fixed_sentences)
    
    def optimize_readability(self, content: str) -> str:
        """Optimize content for readability"""
        # Ensure proper paragraph breaks
        content = re.sub(r'\n\s*\n', '\n\n', content)
        
        # Fix line breaks
        content = re.sub(r'(?<!\n)\n(?!\n)', ' ', content)
        
        return content
    
    async def improve_translation(self, original: str, translation: str, quality_result: Dict) -> Optional[str]:
        """Improve translation based on quality assessment"""
        logger.info("Attempting to improve translation...")
        
        issues = quality_result.get("issues", [])
        if not issues:
            return None
        
        # Create improvement prompt
        improvement_prompt = f"""The following translation has quality issues. Please provide an improved version.

Original text: {original}
Current translation: {translation}
Issues identified: {', '.join(issues)}

Please provide an improved translation that addresses these issues:"""
        
        # Try to get improved translation
        for provider in self.providers:
            try:
                if provider == "openai" and self.openai_client:
                    response = await self.openai_client.ChatCompletion.acreate(
                        model=self.config["apis"]["openai"]["model"],
                        messages=[
                            {"role": "system", "content": "You are a professional translator focused on improving translation quality."},
                            {"role": "user", "content": improvement_prompt}
                        ],
                        max_tokens=self.config["apis"]["openai"]["max_tokens"],
                        temperature=0.2
                    )
                    return response.choices[0].message.content.strip()
                    
            except Exception as e:
                logger.warning(f"Improvement failed with {provider}: {e}")
                continue
        
        return None
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()
        logger.info("Translation engine cleaned up")