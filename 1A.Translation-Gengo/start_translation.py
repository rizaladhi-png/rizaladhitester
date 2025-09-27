#!/usr/bin/env python3
"""
1A.Translation-Gengo Startup Script
Main entry point for the translation automation system
"""

import sys
import asyncio
import argparse
from pathlib import Path
from loguru import logger

# Add Scripts directory to path
scripts_dir = Path(__file__).parent / "Scripts"
sys.path.insert(0, str(scripts_dir))

from main import TranslationAutomation

def setup_logging():
    """Setup logging for the startup script"""
    log_dir = Path(__file__).parent / "Logs"
    log_dir.mkdir(exist_ok=True)
    
    logger.remove()
    logger.add(
        log_dir / "startup.log",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
        rotation="10 MB"
    )
    logger.add(
        sys.stdout,
        level="INFO",
        format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}"
    )

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="1A.Translation-Gengo - Automated Translation System"
    )
    
    parser.add_argument(
        "--config",
        type=str,
        default="Config/config.json",
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--input-dir",
        type=str,
        default="Input",
        help="Input directory for files to translate"
    )
    
    parser.add_argument(
        "--output-dir",
        type=str,
        default="Output",
        help="Output directory for translated files"
    )
    
    parser.add_argument(
        "--test-mode",
        action="store_true",
        help="Run in test mode with sample files"
    )
    
    parser.add_argument(
        "--accuracy-test",
        action="store_true",
        help="Run accuracy assessment test"
    )
    
    parser.add_argument(
        "--setup",
        action="store_true",
        help="Run system setup and installation"
    )
    
    return parser.parse_args()

async def run_setup():
    """Run system setup"""
    logger.info("Running system setup...")
    
    try:
        from setup import TranslationSetup
        setup = TranslationSetup()
        success = setup.run_setup()
        
        if success:
            logger.info("✅ Setup completed successfully!")
            return True
        else:
            logger.error("❌ Setup failed. Please check the logs.")
            return False
            
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        return False

async def run_accuracy_test():
    """Run accuracy assessment test"""
    logger.info("Running accuracy assessment test...")
    
    try:
        from accuracy_assessment import AccuracyAssessment
        assessor = AccuracyAssessment()
        
        results = await assessor.run_comprehensive_test()
        report = assessor.generate_report(results)
        
        print("\n" + report)
        
        # Save results
        results_file = Path(__file__).parent / "Logs" / "accuracy_test_results.json"
        import json
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        success = results["overall_accuracy"] >= 0.98
        if success:
            logger.info("✅ Accuracy test passed (≥98%)")
        else:
            logger.error("❌ Accuracy test failed (<98%)")
        
        return success
        
    except Exception as e:
        logger.error(f"Accuracy test failed: {e}")
        return False

async def run_test_mode():
    """Run in test mode with sample files"""
    logger.info("Running in test mode...")
    
    try:
        # Copy sample files to input directory
        input_dir = Path(__file__).parent / "Input"
        input_dir.mkdir(exist_ok=True)
        
        sample_files = [
            "sample_text.txt",
            "sample_technical.txt"
        ]
        
        for sample_file in sample_files:
            sample_path = input_dir / sample_file
            if not sample_path.exists():
                logger.warning(f"Sample file not found: {sample_file}")
        
        # Run translation automation
        config_path = Path(__file__).parent / "Config" / "config.json"
        automation = TranslationAutomation(config_path)
        await automation.run()
        
        logger.info("✅ Test mode completed")
        return True
        
    except Exception as e:
        logger.error(f"Test mode failed: {e}")
        return False

async def run_normal_mode(args):
    """Run in normal mode"""
    logger.info("Starting 1A.Translation-Gengo automation system...")
    
    try:
        # Load configuration
        config_path = Path(__file__).parent / args.config
        if not config_path.exists():
            logger.error(f"Configuration file not found: {config_path}")
            return False
        
        # Initialize automation system
        automation = TranslationAutomation(config_path)
        
        # Run automation
        await automation.run()
        
        logger.info("✅ Translation automation completed successfully")
        return True
        
    except KeyboardInterrupt:
        logger.info("Automation interrupted by user")
        return True
    except Exception as e:
        logger.error(f"Automation failed: {e}")
        return False

def display_banner():
    """Display system banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    1A.Translation-Gengo                     ║
║              Automated Translation System                    ║
║                                                              ║
║  Features:                                                   ║
║  • High-quality AI translation (>98% accuracy)              ║
║  • Human-like behavior simulation                            ║
║  • Multi-format file support                                 ║
║  • Automated quality control                                 ║
║  • Gengo platform integration                                ║
║                                                              ║
║  Version: 1.0.0                                              ║
║  Author: Translation Automation System                       ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)

def main():
    """Main entry point"""
    # Display banner
    display_banner()
    
    # Setup logging
    setup_logging()
    
    # Parse arguments
    args = parse_arguments()
    
    logger.info("Starting 1A.Translation-Gengo system...")
    
    try:
        if args.setup:
            # Run setup
            success = asyncio.run(run_setup())
        elif args.accuracy_test:
            # Run accuracy test
            success = asyncio.run(run_accuracy_test())
        elif args.test_mode:
            # Run test mode
            success = asyncio.run(run_test_mode())
        else:
            # Run normal mode
            success = asyncio.run(run_normal_mode(args))
        
        if success:
            logger.info("🎉 System operation completed successfully!")
            sys.exit(0)
        else:
            logger.error("💥 System operation failed!")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Operation interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()