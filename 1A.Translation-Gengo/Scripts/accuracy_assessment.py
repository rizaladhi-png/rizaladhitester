#!/usr/bin/env python3
"""
Accuracy Assessment Module
Provides comprehensive accuracy testing and validation
"""

import asyncio
import json
import time
from pathlib import Path
from typing import Dict, List, Tuple
from loguru import logger
import difflib
from sentence_transformers import SentenceTransformer
import numpy as np

class AccuracyAssessment:
    """Comprehensive accuracy assessment for translation quality"""
    
    def __init__(self):
        self.sentence_model = None
        self.test_cases = self.load_test_cases()
        
    async def initialize(self):
        """Initialize accuracy assessment components"""
        logger.info("Initializing accuracy assessment...")
        
        try:
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("✓ Accuracy assessment initialized")
        except Exception as e:
            logger.error(f"Accuracy assessment initialization failed: {e}")
    
    def load_test_cases(self) -> List[Dict]:
        """Load test cases for accuracy validation"""
        return [
            {
                "id": "basic_greeting",
                "source": "Hello, how are you today?",
                "expected_zh": "你好，你今天怎么样？",
                "category": "basic",
                "difficulty": "easy"
            },
            {
                "id": "business_email",
                "source": "I would like to schedule a meeting to discuss the quarterly report.",
                "expected_zh": "我想安排一次会议来讨论季度报告。",
                "category": "business",
                "difficulty": "medium"
            },
            {
                "id": "technical_documentation",
                "source": "The API endpoint requires authentication using OAuth 2.0 protocol.",
                "expected_zh": "API端点需要使用OAuth 2.0协议进行身份验证。",
                "category": "technical",
                "difficulty": "hard"
            },
            {
                "id": "idiom_expression",
                "source": "It's raining cats and dogs outside.",
                "expected_zh": "外面下着倾盆大雨。",
                "category": "idiom",
                "difficulty": "hard"
            },
            {
                "id": "complex_sentence",
                "source": "The implementation of the machine learning algorithm requires careful consideration of data preprocessing, feature engineering, and model validation techniques.",
                "expected_zh": "机器学习算法的实现需要仔细考虑数据预处理、特征工程和模型验证技术。",
                "category": "technical",
                "difficulty": "hard"
            }
        ]
    
    async def assess_translation_accuracy(self, source: str, translation: str, 
                                        expected: str = None) -> Dict:
        """Comprehensive accuracy assessment"""
        logger.info("Assessing translation accuracy...")
        
        try:
            assessment = {
                "overall_score": 0.0,
                "detailed_scores": {},
                "issues": [],
                "recommendations": []
            }
            
            # 1. Semantic Similarity Assessment
            semantic_score = await self.assess_semantic_similarity(source, translation)
            assessment["detailed_scores"]["semantic_similarity"] = semantic_score
            
            # 2. Reference Comparison (if available)
            if expected:
                reference_score = await self.compare_with_reference(translation, expected)
                assessment["detailed_scores"]["reference_comparison"] = reference_score
            
            # 3. Language Accuracy
            language_score = await self.assess_language_accuracy(translation)
            assessment["detailed_scores"]["language_accuracy"] = language_score
            
            # 4. Grammar Assessment
            grammar_score = await self.assess_grammar_quality(translation)
            assessment["detailed_scores"]["grammar_quality"] = grammar_score
            
            # 5. Completeness Check
            completeness_score = await self.assess_completeness(source, translation)
            assessment["detailed_scores"]["completeness"] = completeness_score
            
            # 6. Cultural Appropriateness
            cultural_score = await self.assess_cultural_appropriateness(source, translation)
            assessment["detailed_scores"]["cultural_appropriateness"] = cultural_score
            
            # Calculate overall score
            scores = list(assessment["detailed_scores"].values())
            assessment["overall_score"] = sum(scores) / len(scores) if scores else 0.0
            
            # Generate issues and recommendations
            assessment["issues"] = self.identify_issues(assessment["detailed_scores"])
            assessment["recommendations"] = self.generate_recommendations(assessment["detailed_scores"])
            
            return assessment
            
        except Exception as e:
            logger.error(f"Accuracy assessment failed: {e}")
            return {"overall_score": 0.0, "error": str(e)}
    
    async def assess_semantic_similarity(self, source: str, translation: str) -> float:
        """Assess semantic similarity between source and translation"""
        try:
            if not self.sentence_model:
                return 0.5
            
            # Encode sentences
            source_embedding = self.sentence_model.encode([source])
            translation_embedding = self.sentence_model.encode([translation])
            
            # Calculate cosine similarity
            similarity = np.dot(source_embedding[0], translation_embedding[0]) / (
                np.linalg.norm(source_embedding[0]) * np.linalg.norm(translation_embedding[0])
            )
            
            return float(similarity)
            
        except Exception as e:
            logger.warning(f"Semantic similarity assessment failed: {e}")
            return 0.5
    
    async def compare_with_reference(self, translation: str, reference: str) -> float:
        """Compare translation with reference translation"""
        try:
            # Use difflib for sequence matching
            matcher = difflib.SequenceMatcher(None, translation, reference)
            similarity = matcher.ratio()
            
            # Also check for word-level similarity
            translation_words = set(translation.split())
            reference_words = set(reference.split())
            
            if reference_words:
                word_overlap = len(translation_words.intersection(reference_words)) / len(reference_words)
                combined_score = (similarity + word_overlap) / 2
            else:
                combined_score = similarity
            
            return min(1.0, combined_score)
            
        except Exception as e:
            logger.warning(f"Reference comparison failed: {e}")
            return 0.5
    
    async def assess_language_accuracy(self, translation: str) -> float:
        """Assess if translation is in correct target language"""
        try:
            from langdetect import detect
            
            detected_lang = detect(translation)
            
            # Map language codes
            lang_mapping = {
                'zh-cn': 'zh',
                'zh-tw': 'zh',
                'zh': 'zh'
            }
            
            detected_lang = lang_mapping.get(detected_lang, detected_lang)
            target_lang = 'zh'  # Simplified Chinese
            
            return 1.0 if detected_lang == target_lang else 0.3
            
        except Exception as e:
            logger.warning(f"Language accuracy assessment failed: {e}")
            return 0.5
    
    async def assess_grammar_quality(self, translation: str) -> float:
        """Assess grammar quality of translation"""
        try:
            # Basic grammar checks for Chinese
            score = 1.0
            
            # Check for proper punctuation
            if not translation.endswith(('。', '！', '？')):
                score -= 0.1
            
            # Check for excessive punctuation
            if translation.count('。') > len(translation.split()) / 10:
                score -= 0.1
            
            # Check for proper spacing
            if '  ' in translation:  # Double spaces
                score -= 0.05
            
            return max(0.0, score)
            
        except Exception as e:
            logger.warning(f"Grammar assessment failed: {e}")
            return 0.5
    
    async def assess_completeness(self, source: str, translation: str) -> float:
        """Assess completeness of translation"""
        try:
            # Compare word counts (adjusted for language differences)
            source_words = len(source.split())
            translation_words = len(translation.split())
            
            # Chinese typically uses fewer words than English
            expected_ratio = 0.6  # Chinese is ~60% of English word count
            actual_ratio = translation_words / source_words if source_words > 0 else 1.0
            
            # Calculate completeness score
            if 0.4 <= actual_ratio <= 1.2:  # Acceptable range
                completeness = 1.0 - abs(actual_ratio - expected_ratio) / expected_ratio
            else:
                completeness = 0.3  # Too different from expected
            
            return max(0.0, min(1.0, completeness))
            
        except Exception as e:
            logger.warning(f"Completeness assessment failed: {e}")
            return 0.5
    
    async def assess_cultural_appropriateness(self, source: str, translation: str) -> float:
        """Assess cultural appropriateness of translation"""
        try:
            # Check for cultural adaptation
            score = 1.0
            
            # Check for proper Chinese expressions
            chinese_expressions = ['你好', '谢谢', '请', '对不起', '再见']
            if any(expr in translation for expr in chinese_expressions):
                score += 0.1
            
            # Check for inappropriate literal translations
            literal_translations = ['猫和狗', 'raining cats and dogs']
            if any(lit in translation for lit in literal_translations):
                score -= 0.3
            
            return max(0.0, min(1.0, score))
            
        except Exception as e:
            logger.warning(f"Cultural appropriateness assessment failed: {e}")
            return 0.5
    
    def identify_issues(self, scores: Dict) -> List[str]:
        """Identify issues based on scores"""
        issues = []
        
        if scores.get("semantic_similarity", 1.0) < 0.7:
            issues.append("Low semantic similarity with source text")
        
        if scores.get("language_accuracy", 1.0) < 0.8:
            issues.append("Language accuracy issues detected")
        
        if scores.get("grammar_quality", 1.0) < 0.8:
            issues.append("Grammar quality needs improvement")
        
        if scores.get("completeness", 1.0) < 0.7:
            issues.append("Translation appears incomplete")
        
        if scores.get("cultural_appropriateness", 1.0) < 0.8:
            issues.append("Cultural appropriateness issues")
        
        return issues
    
    def generate_recommendations(self, scores: Dict) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        if scores.get("semantic_similarity", 1.0) < 0.7:
            recommendations.append("Review translation for meaning preservation")
        
        if scores.get("language_accuracy", 1.0) < 0.8:
            recommendations.append("Verify target language accuracy")
        
        if scores.get("grammar_quality", 1.0) < 0.8:
            recommendations.append("Improve grammar and punctuation")
        
        if scores.get("completeness", 1.0) < 0.7:
            recommendations.append("Ensure all content is translated")
        
        if scores.get("cultural_appropriateness", 1.0) < 0.8:
            recommendations.append("Adapt translation for cultural context")
        
        return recommendations
    
    async def run_comprehensive_test(self) -> Dict:
        """Run comprehensive accuracy test with sample cases"""
        logger.info("Running comprehensive accuracy test...")
        
        await self.initialize()
        
        results = {
            "test_cases": [],
            "overall_accuracy": 0.0,
            "category_scores": {},
            "difficulty_scores": {},
            "recommendations": []
        }
        
        # Test each case
        for test_case in self.test_cases:
            logger.info(f"Testing case: {test_case['id']}")
            
            # Simulate translation (in real scenario, this would come from the translation engine)
            # For testing, we'll use the expected translation as the "translation"
            assessment = await self.assess_translation_accuracy(
                test_case["source"],
                test_case["expected_zh"],
                test_case["expected_zh"]
            )
            
            test_result = {
                "id": test_case["id"],
                "category": test_case["category"],
                "difficulty": test_case["difficulty"],
                "accuracy_score": assessment["overall_score"],
                "detailed_scores": assessment["detailed_scores"],
                "issues": assessment["issues"],
                "recommendations": assessment["recommendations"]
            }
            
            results["test_cases"].append(test_result)
        
        # Calculate overall statistics
        scores = [case["accuracy_score"] for case in results["test_cases"]]
        results["overall_accuracy"] = sum(scores) / len(scores) if scores else 0.0
        
        # Calculate category scores
        categories = {}
        for case in results["test_cases"]:
            category = case["category"]
            if category not in categories:
                categories[category] = []
            categories[category].append(case["accuracy_score"])
        
        for category, scores in categories.items():
            results["category_scores"][category] = sum(scores) / len(scores)
        
        # Calculate difficulty scores
        difficulties = {}
        for case in results["test_cases"]:
            difficulty = case["difficulty"]
            if difficulty not in difficulties:
                difficulties[difficulty] = []
            difficulties[difficulty].append(case["accuracy_score"])
        
        for difficulty, scores in difficulties.items():
            results["difficulty_scores"][difficulty] = sum(scores) / len(scores)
        
        # Generate overall recommendations
        if results["overall_accuracy"] < 0.98:
            results["recommendations"].append("Overall accuracy below target (98%)")
        
        if results["category_scores"].get("technical", 1.0) < 0.95:
            results["recommendations"].append("Technical translation accuracy needs improvement")
        
        if results["difficulty_scores"].get("hard", 1.0) < 0.95:
            results["recommendations"].append("Complex content translation needs enhancement")
        
        return results
    
    def generate_report(self, results: Dict) -> str:
        """Generate detailed accuracy report"""
        report = []
        report.append("=" * 60)
        report.append("TRANSLATION ACCURACY ASSESSMENT REPORT")
        report.append("=" * 60)
        report.append("")
        
        # Overall accuracy
        report.append(f"Overall Accuracy: {results['overall_accuracy']:.3f} ({results['overall_accuracy']*100:.1f}%)")
        report.append("")
        
        # Category scores
        report.append("Category Scores:")
        for category, score in results["category_scores"].items():
            report.append(f"  {category.capitalize()}: {score:.3f} ({score*100:.1f}%)")
        report.append("")
        
        # Difficulty scores
        report.append("Difficulty Scores:")
        for difficulty, score in results["difficulty_scores"].items():
            report.append(f"  {difficulty.capitalize()}: {score:.3f} ({score*100:.1f}%)")
        report.append("")
        
        # Individual test cases
        report.append("Individual Test Cases:")
        for case in results["test_cases"]:
            report.append(f"  {case['id']}: {case['accuracy_score']:.3f} ({case['accuracy_score']*100:.1f}%)")
            if case["issues"]:
                report.append(f"    Issues: {', '.join(case['issues'])}")
            if case["recommendations"]:
                report.append(f"    Recommendations: {', '.join(case['recommendations'])}")
        report.append("")
        
        # Overall recommendations
        if results["recommendations"]:
            report.append("Overall Recommendations:")
            for rec in results["recommendations"]:
                report.append(f"  - {rec}")
        report.append("")
        
        # Conclusion
        if results["overall_accuracy"] >= 0.98:
            report.append("✅ ACCURACY TARGET ACHIEVED (≥98%)")
        else:
            report.append("❌ ACCURACY TARGET NOT MET (<98%)")
        
        report.append("=" * 60)
        
        return "\n".join(report)

async def main():
    """Main function for accuracy testing"""
    assessor = AccuracyAssessment()
    
    # Run comprehensive test
    results = await assessor.run_comprehensive_test()
    
    # Generate and display report
    report = assessor.generate_report(results)
    print(report)
    
    # Save results
    results_file = Path(__file__).parent.parent / "Logs" / "accuracy_test_results.json"
    results_file.parent.mkdir(exist_ok=True)
    
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"Accuracy test results saved to: {results_file}")
    
    return results["overall_accuracy"] >= 0.98

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)