#!/usr/bin/env python3
"""
Setup script for 1A.Translation-Gengo automation system
This script prepares the environment and installs all required dependencies
"""

import os
import sys
import json
import subprocess
import platform
from pathlib import Path
from loguru import logger

class TranslationSetup:
    def __init__(self):
        self.base_dir = Path(__file__).parent.parent
        self.config_path = self.base_dir / "Config" / "config.json"
        self.setup_logger()
        
    def setup_logger(self):
        """Setup logging configuration"""
        log_dir = self.base_dir / "Logs"
        log_dir.mkdir(exist_ok=True)
        
        logger.remove()
        logger.add(
            log_dir / "setup.log",
            level="INFO",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
            rotation="10 MB"
        )
        logger.add(
            sys.stdout,
            level="INFO",
            format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}"
        )
    
    def check_system_requirements(self):
        """Check if system meets requirements"""
        logger.info("Checking system requirements...")
        
        # Check Python version
        python_version = sys.version_info
        if python_version < (3, 8):
            logger.error(f"Python 3.8+ required, found {python_version.major}.{python_version.minor}")
            return False
        
        logger.info(f"Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
        
        # Check available tools
        tools = {
            'python3': 'Python 3.x',
            'node': 'Node.js',
            'git': 'Git',
            'pip': 'Python Package Manager'
        }
        
        for tool, name in tools.items():
            try:
                result = subprocess.run([tool, '--version'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    version = result.stdout.strip().split('\n')[0]
                    logger.info(f"✓ {name}: {version}")
                else:
                    logger.warning(f"✗ {name}: Not found")
            except (subprocess.TimeoutExpired, FileNotFoundError):
                logger.warning(f"✗ {name}: Not found")
        
        return True
    
    def install_python_dependencies(self):
        """Install Python dependencies"""
        logger.info("Installing Python dependencies...")
        
        requirements_file = self.base_dir / "requirements.txt"
        if not requirements_file.exists():
            logger.error("requirements.txt not found")
            return False
        
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
            ], check=True, cwd=self.base_dir)
            logger.info("✓ Python dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to install Python dependencies: {e}")
            return False
    
    def install_node_dependencies(self):
        """Install Node.js dependencies"""
        logger.info("Installing Node.js dependencies...")
        
        package_json = self.base_dir / "package.json"
        if not package_json.exists():
            logger.error("package.json not found")
            return False
        
        try:
            subprocess.run(["npm", "install"], check=True, cwd=self.base_dir)
            logger.info("✓ Node.js dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to install Node.js dependencies: {e}")
            return False
    
    def setup_directories(self):
        """Create necessary directories"""
        logger.info("Setting up directory structure...")
        
        directories = [
            "Input", "Output", "Logs", "Glossary", "Database", 
            "Backup", "temp", "Scripts/modules"
        ]
        
        for directory in directories:
            dir_path = self.base_dir / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"✓ Created directory: {directory}")
    
    def create_config_template(self):
        """Create configuration template if it doesn't exist"""
        config_file = self.base_dir / "Config" / "config_template.json"
        
        if not config_file.exists():
            logger.info("Creating configuration template...")
            
            # Copy the main config as template
            main_config = self.base_dir / "Config" / "config.json"
            if main_config.exists():
                import shutil
                shutil.copy2(main_config, config_file)
                logger.info("✓ Configuration template created")
    
    def download_nltk_data(self):
        """Download required NLTK data"""
        logger.info("Downloading NLTK data...")
        
        try:
            import nltk
            nltk_data = [
                'punkt', 'stopwords', 'wordnet', 'averaged_perceptron_tagger',
                'maxent_ne_chunker', 'words', 'vader_lexicon'
            ]
            
            for data in nltk_data:
                try:
                    nltk.download(data, quiet=True)
                    logger.info(f"✓ Downloaded NLTK data: {data}")
                except Exception as e:
                    logger.warning(f"Failed to download {data}: {e}")
            
            return True
        except ImportError:
            logger.warning("NLTK not available, skipping data download")
            return False
    
    def setup_webdriver(self):
        """Setup Chrome WebDriver for browser automation"""
        logger.info("Setting up WebDriver...")
        
        try:
            from selenium import webdriver
            from webdriver_manager.chrome import ChromeDriverManager
            from selenium.webdriver.chrome.service import Service
            
            # Download and setup ChromeDriver
            driver_path = ChromeDriverManager().install()
            logger.info(f"✓ ChromeDriver installed: {driver_path}")
            
            # Test WebDriver
            service = Service(driver_path)
            options = webdriver.ChromeOptions()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            
            driver = webdriver.Chrome(service=service, options=options)
            driver.get("https://www.google.com")
            driver.quit()
            
            logger.info("✓ WebDriver test successful")
            return True
            
        except Exception as e:
            logger.error(f"WebDriver setup failed: {e}")
            return False
    
    def create_startup_script(self):
        """Create startup script for easy system launch"""
        startup_script = self.base_dir / "start_translation.py"
        
        script_content = '''#!/usr/bin/env python3
"""
Startup script for 1A.Translation-Gengo
"""

import sys
from pathlib import Path

# Add Scripts directory to path
scripts_dir = Path(__file__).parent / "Scripts"
sys.path.insert(0, str(scripts_dir))

from main import TranslationAutomation

if __name__ == "__main__":
    automation = TranslationAutomation()
    automation.run()
'''
        
        with open(startup_script, 'w') as f:
            f.write(script_content)
        
        # Make executable on Unix systems
        if platform.system() != "Windows":
            os.chmod(startup_script, 0o755)
        
        logger.info("✓ Startup script created")
    
    def run_setup(self):
        """Run complete setup process"""
        logger.info("Starting 1A.Translation-Gengo setup...")
        
        steps = [
            ("System Requirements Check", self.check_system_requirements),
            ("Directory Setup", self.setup_directories),
            ("Python Dependencies", self.install_python_dependencies),
            ("Node.js Dependencies", self.install_node_dependencies),
            ("NLTK Data Download", self.download_nltk_data),
            ("WebDriver Setup", self.setup_webdriver),
            ("Configuration Template", self.create_config_template),
            ("Startup Script", self.create_startup_script)
        ]
        
        failed_steps = []
        
        for step_name, step_function in steps:
            logger.info(f"Running: {step_name}")
            try:
                if not step_function():
                    failed_steps.append(step_name)
                    logger.error(f"Failed: {step_name}")
                else:
                    logger.info(f"Completed: {step_name}")
            except Exception as e:
                logger.error(f"Error in {step_name}: {e}")
                failed_steps.append(step_name)
        
        if failed_steps:
            logger.error(f"Setup completed with errors in: {', '.join(failed_steps)}")
            logger.info("Please check the logs and resolve the issues before proceeding")
            return False
        else:
            logger.info("✓ Setup completed successfully!")
            logger.info("Next steps:")
            logger.info("1. Configure your API keys in Config/config.json")
            logger.info("2. Update Gengo credentials in the config file")
            logger.info("3. Run: python3 start_translation.py")
            return True

def main():
    setup = TranslationSetup()
    success = setup.run_setup()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()