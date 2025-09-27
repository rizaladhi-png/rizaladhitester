#!/usr/bin/env python3
"""
Test script to verify installation and configuration
"""

import sys
import asyncio
from pathlib import Path
from loguru import logger

# Add modules to path
sys.path.append(str(Path(__file__).parent / "modules"))

def test_imports():
    """Test if all required modules can be imported"""
    logger.info("Testing module imports...")
    
    try:
        import selenium
        logger.info("✓ Selenium imported successfully")
    except ImportError as e:
        logger.error(f"✗ Selenium import failed: {e}")
        return False
    
    try:
        import requests
        logger.info("✓ Requests imported successfully")
    except ImportError as e:
        logger.error(f"✗ Requests import failed: {e}")
        return False
    
    try:
        import deepl
        logger.info("✓ DeepL imported successfully")
    except ImportError as e:
        logger.error(f"✗ DeepL import failed: {e}")
        return False
    
    try:
        import openai
        logger.info("✓ OpenAI imported successfully")
    except ImportError as e:
        logger.error(f"✗ OpenAI import failed: {e}")
        return False
    
    try:
        from anthropic import Anthropic
        logger.info("✓ Anthropic imported successfully")
    except ImportError as e:
        logger.error(f"✗ Anthropic import failed: {e}")
        return False
    
    try:
        import nltk
        logger.info("✓ NLTK imported successfully")
    except ImportError as e:
        logger.error(f"✗ NLTK import failed: {e}")
        return False
    
    try:
        import spacy
        logger.info("✓ spaCy imported successfully")
    except ImportError as e:
        logger.error(f"✗ spaCy import failed: {e}")
        return False
    
    try:
        from sentence_transformers import SentenceTransformer
        logger.info("✓ Sentence Transformers imported successfully")
    except ImportError as e:
        logger.error(f"✗ Sentence Transformers import failed: {e}")
        return False
    
    return True

def test_nltk_data():
    """Test if NLTK data is available"""
    logger.info("Testing NLTK data...")
    
    try:
        import nltk
        
        required_data = [
            'punkt', 'stopwords', 'wordnet', 'averaged_perceptron_tagger',
            'maxent_ne_chunker', 'words', 'vader_lexicon'
        ]
        
        for data in required_data:
            try:
                nltk.data.find(f'tokenizers/{data}')
                logger.info(f"✓ NLTK data '{data}' found")
            except LookupError:
                logger.warning(f"✗ NLTK data '{data}' not found")
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"NLTK data test failed: {e}")
        return False

def test_spacy_models():
    """Test if spaCy models are available"""
    logger.info("Testing spaCy models...")
    
    try:
        import spacy
        
        models = ['en_core_web_sm', 'zh_core_web_sm']
        
        for model in models:
            try:
                nlp = spacy.load(model)
                logger.info(f"✓ spaCy model '{model}' loaded successfully")
            except OSError:
                logger.warning(f"✗ spaCy model '{model}' not found")
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"spaCy models test failed: {e}")
        return False

def test_webdriver():
    """Test WebDriver functionality"""
    logger.info("Testing WebDriver...")
    
    try:
        from selenium import webdriver
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        
        # Setup Chrome options
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        # Create driver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        # Test navigation
        driver.get("https://www.google.com")
        title = driver.title
        
        driver.quit()
        
        if "Google" in title:
            logger.info("✓ WebDriver test successful")
            return True
        else:
            logger.error("✗ WebDriver test failed - unexpected title")
            return False
            
    except Exception as e:
        logger.error(f"WebDriver test failed: {e}")
        return False

def test_configuration():
    """Test configuration file"""
    logger.info("Testing configuration...")
    
    try:
        import json
        from pathlib import Path
        
        config_path = Path(__file__).parent.parent / "Config" / "config.json"
        
        if not config_path.exists():
            logger.error("✗ Configuration file not found")
            return False
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Check required sections
        required_sections = ['system', 'apis', 'gengo', 'translation', 'quality_control']
        
        for section in required_sections:
            if section not in config:
                logger.error(f"✗ Missing configuration section: {section}")
                return False
        
        # Check API keys
        api_sections = ['deepl', 'openai', 'anthropic']
        for api in api_sections:
            if config['apis'][api]['api_key'] == f"YOUR_{api.upper()}_API_KEY_HERE":
                logger.warning(f"⚠ {api.upper()} API key not configured")
        
        # Check Gengo credentials
        if config['gengo']['username'] == "YOUR_GENGO_USERNAME":
            logger.warning("⚠ Gengo username not configured")
        
        logger.info("✓ Configuration file is valid")
        return True
        
    except Exception as e:
        logger.error(f"Configuration test failed: {e}")
        return False

def test_file_processing():
    """Test file processing capabilities"""
    logger.info("Testing file processing...")
    
    try:
        # Create test file
        test_file = Path(__file__).parent.parent / "Input" / "test.txt"
        test_file.parent.mkdir(exist_ok=True)
        
        test_content = "This is a test file for translation processing."
        with open(test_file, 'w') as f:
            f.write(test_content)
        
        # Test file reading
        with open(test_file, 'r') as f:
            content = f.read()
        
        if content == test_content:
            logger.info("✓ File processing test successful")
            return True
        else:
            logger.error("✗ File processing test failed")
            return False
            
    except Exception as e:
        logger.error(f"File processing test failed: {e}")
        return False

async def test_translation_engine():
    """Test translation engine"""
    logger.info("Testing translation engine...")
    
    try:
        from translation_engine import TranslationEngine
        import json
        
        # Load config
        config_path = Path(__file__).parent.parent / "Config" / "config.json"
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Initialize engine
        engine = TranslationEngine(config)
        await engine.initialize()
        
        # Test basic functionality
        test_text = "Hello, world!"
        processed = await engine.preprocess_content(test_text, "en")
        
        if processed:
            logger.info("✓ Translation engine test successful")
            return True
        else:
            logger.error("✗ Translation engine test failed")
            return False
            
    except Exception as e:
        logger.error(f"Translation engine test failed: {e}")
        return False

def main():
    """Run all tests"""
    logger.info("Starting installation tests...")
    
    tests = [
        ("Module Imports", test_imports),
        ("NLTK Data", test_nltk_data),
        ("spaCy Models", test_spacy_models),
        ("WebDriver", test_webdriver),
        ("Configuration", test_configuration),
        ("File Processing", test_file_processing),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n--- Running {test_name} Test ---")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"{test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Run async test
    logger.info(f"\n--- Running Translation Engine Test ---")
    try:
        result = asyncio.run(test_translation_engine())
        results.append(("Translation Engine", result))
    except Exception as e:
        logger.error(f"Translation Engine test crashed: {e}")
        results.append(("Translation Engine", False))
    
    # Summary
    logger.info("\n" + "="*50)
    logger.info("TEST SUMMARY")
    logger.info("="*50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! Installation is successful.")
        return True
    else:
        logger.error("❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)