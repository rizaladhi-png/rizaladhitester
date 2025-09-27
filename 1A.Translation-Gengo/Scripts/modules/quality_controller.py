#!/usr/bin/env python3
"""
Quality Controller Module
Handles translation quality assessment and improvement
"""

import asyncio
import re
from typing import Dict, List, Optional, Tuple
from loguru import logger
import difflib
from collections import Counter
import nltk
from textstat import flesch_reading_ease, flesch_kincaid_grade
from langdetect import detect, LangDetectException
import spacy
from sentence_transformers import SentenceTransformer
import numpy as np

class QualityController:
    """Handles translation quality assessment and improvement"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.quality_threshold = config["translation"]["quality_threshold"]
        
        # Initialize NLP models
        self.sentence_model = None
        self.nlp_models = {}
        
        # Quality assessment components
        self.grammar_checker = GrammarChecker()
        self.consistency_checker = ConsistencyChecker()
        self.terminology_checker = TerminologyChecker()
        self.readability_checker = ReadabilityChecker()
        
    async def initialize(self):
        """Initialize quality control components"""
        logger.info("Initializing quality controller...")
        
        try:
            # Initialize sentence transformer for semantic similarity
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Initialize spaCy models for different languages
            languages = ['en', 'zh', 'ja', 'ko', 'es', 'fr', 'de']
            for lang in languages:
                try:
                    if lang == 'en':
                        self.nlp_models[lang] = spacy.load('en_core_web_sm')
                    elif lang == 'zh':
                        self.nlp_models[lang] = spacy.load('zh_core_web_sm')
                    # Add more language models as needed
                except OSError:
                    logger.warning(f"spaCy model for {lang} not found, skipping")
            
            logger.info("✓ Quality controller initialized")
            
        except Exception as e:
            logger.error(f"Quality controller initialization failed: {e}")
    
    async def assess_quality(self, original: str, translation: str, 
                           source_lang: str, target_lang: str) -> Dict:
        """Comprehensive quality assessment of translation"""
        logger.info("Assessing translation quality...")
        
        try:
            # Initialize quality metrics
            quality_metrics = {
                "confidence_score": 0.0,
                "issues": [],
                "suggestions": [],
                "detailed_scores": {}
            }
            
            # Run quality checks
            checks = [
                self.check_grammar_quality(translation, target_lang),
                self.check_consistency(original, translation),
                self.check_terminology(original, translation, source_lang, target_lang),
                self.check_readability(translation, target_lang),
                self.check_semantic_similarity(original, translation),
                self.check_language_accuracy(translation, target_lang),
                self.check_formatting_preservation(original, translation),
                self.check_completeness(original, translation)
            ]
            
            # Execute all checks
            results = await asyncio.gather(*checks, return_exceptions=True)
            
            # Process results
            total_score = 0
            valid_checks = 0
            
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.warning(f"Quality check {i} failed: {result}")
                    continue
                
                if isinstance(result, dict):
                    score = result.get("score", 0)
                    issues = result.get("issues", [])
                    suggestions = result.get("suggestions", [])
                    
                    quality_metrics["detailed_scores"][f"check_{i}"] = score
                    quality_metrics["issues"].extend(issues)
                    quality_metrics["suggestions"].extend(suggestions)
                    
                    total_score += score
                    valid_checks += 1
            
            # Calculate overall confidence score
            if valid_checks > 0:
                quality_metrics["confidence_score"] = total_score / valid_checks
            else:
                quality_metrics["confidence_score"] = 0.0
            
            # Remove duplicate issues and suggestions
            quality_metrics["issues"] = list(set(quality_metrics["issues"]))
            quality_metrics["suggestions"] = list(set(quality_metrics["suggestions"]))
            
            # Determine if quality meets threshold
            meets_threshold = quality_metrics["confidence_score"] >= self.quality_threshold
            
            quality_metrics["meets_threshold"] = meets_threshold
            quality_metrics["threshold"] = self.quality_threshold
            
            logger.info(f"Quality assessment completed: {quality_metrics['confidence_score']:.3f}")
            
            return quality_metrics
            
        except Exception as e:
            logger.error(f"Quality assessment failed: {e}")
            return {
                "confidence_score": 0.0,
                "issues": ["Quality assessment failed"],
                "suggestions": [],
                "meets_threshold": False
            }
    
    async def check_grammar_quality(self, text: str, language: str) -> Dict:
        """Check grammar quality of translation"""
        try:
            return await self.grammar_checker.check_grammar(text, language)
        except Exception as e:
            logger.warning(f"Grammar check failed: {e}")
            return {"score": 0.5, "issues": ["Grammar check failed"], "suggestions": []}
    
    async def check_consistency(self, original: str, translation: str) -> Dict:
        """Check consistency between original and translation"""
        try:
            return await self.consistency_checker.check_consistency(original, translation)
        except Exception as e:
            logger.warning(f"Consistency check failed: {e}")
            return {"score": 0.5, "issues": ["Consistency check failed"], "suggestions": []}
    
    async def check_terminology(self, original: str, translation: str, 
                              source_lang: str, target_lang: str) -> Dict:
        """Check terminology consistency"""
        try:
            return await self.terminology_checker.check_terminology(
                original, translation, source_lang, target_lang
            )
        except Exception as e:
            logger.warning(f"Terminology check failed: {e}")
            return {"score": 0.5, "issues": ["Terminology check failed"], "suggestions": []}
    
    async def check_readability(self, text: str, language: str) -> Dict:
        """Check readability of translation"""
        try:
            return await self.readability_checker.check_readability(text, language)
        except Exception as e:
            logger.warning(f"Readability check failed: {e}")
            return {"score": 0.5, "issues": ["Readability check failed"], "suggestions": []}
    
    async def check_semantic_similarity(self, original: str, translation: str) -> Dict:
        """Check semantic similarity between original and translation"""
        try:
            if not self.sentence_model:
                return {"score": 0.5, "issues": [], "suggestions": []}
            
            # Encode sentences
            original_embedding = self.sentence_model.encode([original])
            translation_embedding = self.sentence_model.encode([translation])
            
            # Calculate cosine similarity
            similarity = np.dot(original_embedding[0], translation_embedding[0]) / (
                np.linalg.norm(original_embedding[0]) * np.linalg.norm(translation_embedding[0])
            )
            
            score = float(similarity)
            
            issues = []
            suggestions = []
            
            if score < 0.7:
                issues.append("Low semantic similarity with original text")
                suggestions.append("Review translation for meaning preservation")
            
            return {
                "score": score,
                "issues": issues,
                "suggestions": suggestions,
                "similarity_score": score
            }
            
        except Exception as e:
            logger.warning(f"Semantic similarity check failed: {e}")
            return {"score": 0.5, "issues": [], "suggestions": []}
    
    async def check_language_accuracy(self, text: str, target_language: str) -> Dict:
        """Check if text is in the correct target language"""
        try:
            detected_lang = detect(text)
            
            # Map language codes
            lang_mapping = {
                'zh-cn': 'zh',
                'zh-tw': 'zh',
                'zh': 'zh'
            }
            
            detected_lang = lang_mapping.get(detected_lang, detected_lang)
            target_lang = lang_mapping.get(target_language, target_language)
            
            score = 1.0 if detected_lang == target_lang else 0.3
            
            issues = []
            suggestions = []
            
            if detected_lang != target_lang:
                issues.append(f"Text appears to be in {detected_lang} instead of {target_lang}")
                suggestions.append("Verify target language accuracy")
            
            return {
                "score": score,
                "issues": issues,
                "suggestions": suggestions,
                "detected_language": detected_lang
            }
            
        except LangDetectException:
            return {"score": 0.5, "issues": ["Could not detect language"], "suggestions": []}
        except Exception as e:
            logger.warning(f"Language accuracy check failed: {e}")
            return {"score": 0.5, "issues": [], "suggestions": []}
    
    async def check_formatting_preservation(self, original: str, translation: str) -> Dict:
        """Check if formatting is preserved in translation"""
        try:
            # Extract formatting elements
            original_formatting = self.extract_formatting_elements(original)
            translation_formatting = self.extract_formatting_elements(translation)
            
            # Compare formatting
            formatting_score = self.compare_formatting(original_formatting, translation_formatting)
            
            issues = []
            suggestions = []
            
            if formatting_score < 0.8:
                issues.append("Formatting not properly preserved")
                suggestions.append("Review and restore original formatting")
            
            return {
                "score": formatting_score,
                "issues": issues,
                "suggestions": suggestions
            }
            
        except Exception as e:
            logger.warning(f"Formatting preservation check failed: {e}")
            return {"score": 0.5, "issues": [], "suggestions": []}
    
    async def check_completeness(self, original: str, translation: str) -> Dict:
        """Check if translation is complete"""
        try:
            # Compare word counts
            original_words = len(original.split())
            translation_words = len(translation.split())
            
            # Calculate completeness ratio
            if original_words > 0:
                completeness_ratio = translation_words / original_words
            else:
                completeness_ratio = 1.0
            
            # Adjust for language differences (some languages are more/less verbose)
            # This is a simplified approach - in practice, you'd use more sophisticated metrics
            adjusted_ratio = completeness_ratio
            
            score = min(1.0, adjusted_ratio)
            
            issues = []
            suggestions = []
            
            if completeness_ratio < 0.7:
                issues.append("Translation appears incomplete")
                suggestions.append("Review for missing content")
            elif completeness_ratio > 1.5:
                issues.append("Translation may be overly verbose")
                suggestions.append("Review for unnecessary additions")
            
            return {
                "score": score,
                "issues": issues,
                "suggestions": suggestions,
                "completeness_ratio": completeness_ratio
            }
            
        except Exception as e:
            logger.warning(f"Completeness check failed: {e}")
            return {"score": 0.5, "issues": [], "suggestions": []}
    
    def extract_formatting_elements(self, text: str) -> Dict:
        """Extract formatting elements from text"""
        return {
            "paragraphs": len(text.split('\n\n')),
            "lines": len(text.split('\n')),
            "bold": len(re.findall(r'\*\*([^*]+)\*\*', text)),
            "italic": len(re.findall(r'\*([^*]+)\*', text)),
            "links": len(re.findall(r'\[([^\]]+)\]\([^)]+\)', text)),
            "lists": len(re.findall(r'^\s*[-*+]\s+', text, re.MULTILINE)),
            "numbers": len(re.findall(r'^\s*\d+\.\s+', text, re.MULTILINE))
        }
    
    def compare_formatting(self, original: Dict, translation: Dict) -> float:
        """Compare formatting elements between original and translation"""
        if not original or not translation:
            return 0.5
        
        total_elements = len(original)
        matching_elements = 0
        
        for key in original:
            if key in translation:
                # Calculate similarity for numeric values
                if isinstance(original[key], (int, float)) and isinstance(translation[key], (int, float)):
                    if original[key] == 0 and translation[key] == 0:
                        matching_elements += 1
                    elif original[key] > 0 and translation[key] > 0:
                        similarity = min(original[key], translation[key]) / max(original[key], translation[key])
                        matching_elements += similarity
                    else:
                        matching_elements += 0
                else:
                    matching_elements += 1 if original[key] == translation[key] else 0
        
        return matching_elements / total_elements if total_elements > 0 else 0.5

class GrammarChecker:
    """Handles grammar checking for different languages"""
    
    async def check_grammar(self, text: str, language: str) -> Dict:
        """Check grammar quality"""
        try:
            # This is a simplified grammar check
            # In a full implementation, you would use language-specific grammar checkers
            
            issues = []
            suggestions = []
            score = 1.0
            
            # Basic grammar checks
            if language == "en":
                score, issues, suggestions = self.check_english_grammar(text)
            elif language == "zh-CN":
                score, issues, suggestions = self.check_chinese_grammar(text)
            else:
                # Generic checks
                score, issues, suggestions = self.check_generic_grammar(text)
            
            return {
                "score": score,
                "issues": issues,
                "suggestions": suggestions
            }
            
        except Exception as e:
            logger.warning(f"Grammar check failed: {e}")
            return {"score": 0.5, "issues": [], "suggestions": []}
    
    def check_english_grammar(self, text: str) -> Tuple[float, List[str], List[str]]:
        """Check English grammar"""
        issues = []
        suggestions = []
        score = 1.0
        
        # Check for common issues
        if re.search(r'\b(a|an)\s+(a|an)\b', text):
            issues.append("Duplicate articles detected")
            suggestions.append("Remove duplicate articles")
            score -= 0.1
        
        if re.search(r'\b\w+\s+\w+\s+\w+\b', text):
            # Check for potential run-on sentences
            sentences = text.split('.')
            for sentence in sentences:
                if len(sentence.split()) > 30:
                    issues.append("Potential run-on sentence detected")
                    suggestions.append("Consider breaking into shorter sentences")
                    score -= 0.05
        
        return max(0.0, score), issues, suggestions
    
    def check_chinese_grammar(self, text: str) -> Tuple[float, List[str], List[str]]:
        """Check Chinese grammar"""
        issues = []
        suggestions = []
        score = 1.0
        
        # Check for common Chinese grammar issues
        if re.search(r'[。，！？；：]\s*[。，！？；：]', text):
            issues.append("Duplicate punctuation detected")
            suggestions.append("Remove duplicate punctuation")
            score -= 0.1
        
        return max(0.0, score), issues, suggestions
    
    def check_generic_grammar(self, text: str) -> Tuple[float, List[str], List[str]]:
        """Generic grammar checks"""
        issues = []
        suggestions = []
        score = 1.0
        
        # Check for excessive punctuation
        if len(re.findall(r'[!]{2,}', text)) > 0:
            issues.append("Excessive exclamation marks")
            suggestions.append("Use single exclamation marks")
            score -= 0.05
        
        return max(0.0, score), issues, suggestions

class ConsistencyChecker:
    """Handles consistency checking between original and translation"""
    
    async def check_consistency(self, original: str, translation: str) -> Dict:
        """Check consistency between original and translation"""
        try:
            issues = []
            suggestions = []
            score = 1.0
            
            # Check sentence count consistency
            original_sentences = len(re.split(r'[.!?]+', original))
            translation_sentences = len(re.split(r'[.!?]+', translation))
            
            if abs(original_sentences - translation_sentences) > 1:
                issues.append("Sentence count mismatch")
                suggestions.append("Ensure all sentences are translated")
                score -= 0.2
            
            # Check for missing content
            original_words = set(original.lower().split())
            translation_words = set(translation.lower().split())
            
            # This is a simplified check - in practice, you'd use more sophisticated methods
            if len(original_words) > 0:
                word_overlap = len(original_words.intersection(translation_words)) / len(original_words)
                if word_overlap < 0.3:
                    issues.append("Low word overlap with original")
                    suggestions.append("Review for missing or changed content")
                    score -= 0.3
            
            return {
                "score": max(0.0, score),
                "issues": issues,
                "suggestions": suggestions
            }
            
        except Exception as e:
            logger.warning(f"Consistency check failed: {e}")
            return {"score": 0.5, "issues": [], "suggestions": []}

class TerminologyChecker:
    """Handles terminology consistency checking"""
    
    async def check_terminology(self, original: str, translation: str, 
                              source_lang: str, target_lang: str) -> Dict:
        """Check terminology consistency"""
        try:
            # This is a simplified terminology check
            # In a full implementation, you would use terminology databases
            
            issues = []
            suggestions = []
            score = 1.0
            
            # Check for technical terms
            technical_terms = self.extract_technical_terms(original)
            
            for term in technical_terms:
                if term.lower() not in translation.lower():
                    issues.append(f"Technical term '{term}' may not be properly translated")
                    suggestions.append(f"Verify translation of '{term}'")
                    score -= 0.1
            
            return {
                "score": max(0.0, score),
                "issues": issues,
                "suggestions": suggestions
            }
            
        except Exception as e:
            logger.warning(f"Terminology check failed: {e}")
            return {"score": 0.5, "issues": [], "suggestions": []}
    
    def extract_technical_terms(self, text: str) -> List[str]:
        """Extract technical terms from text"""
        # Simple technical term extraction
        technical_patterns = [
            r'\b[A-Z]{2,}\b',  # Acronyms
            r'\b\w*API\w*\b',  # API-related terms
            r'\b\w*database\w*\b',  # Database terms
            r'\b\w*software\w*\b',  # Software terms
        ]
        
        terms = []
        for pattern in technical_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            terms.extend(matches)
        
        return list(set(terms))

class ReadabilityChecker:
    """Handles readability assessment"""
    
    async def check_readability(self, text: str, language: str) -> Dict:
        """Check readability of translation"""
        try:
            issues = []
            suggestions = []
            score = 1.0
            
            if language == "en":
                # Use textstat for English readability
                try:
                    flesch_score = flesch_reading_ease(text)
                    fk_grade = flesch_kincaid_grade(text)
                    
                    if flesch_score < 30:
                        issues.append("Text is very difficult to read")
                        suggestions.append("Simplify sentence structure and vocabulary")
                        score -= 0.3
                    elif flesch_score < 50:
                        issues.append("Text is difficult to read")
                        suggestions.append("Consider simplifying some sentences")
                        score -= 0.1
                    
                except Exception:
                    # Fallback to basic checks
                    pass
            
            # Check sentence length
            sentences = re.split(r'[.!?]+', text)
            long_sentences = [s for s in sentences if len(s.split()) > 25]
            
            if len(long_sentences) > len(sentences) * 0.3:
                issues.append("Too many long sentences")
                suggestions.append("Break long sentences into shorter ones")
                score -= 0.2
            
            return {
                "score": max(0.0, score),
                "issues": issues,
                "suggestions": suggestions
            }
            
        except Exception as e:
            logger.warning(f"Readability check failed: {e}")
            return {"score": 0.5, "issues": [], "suggestions": []}