#!/usr/bin/env python3
"""
Browser Automation Module
Handles Gengo platform interaction with human-like behavior
"""

import asyncio
import random
import time
from typing import Dict, List, Optional, Tuple
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from loguru import logger

class BrowserAutomation:
    """Browser automation with human-like behavior for Gengo platform"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.driver = None
        self.wait = None
        self.actions = None
        
        # Human behavior settings
        self.behavior_config = config["gengo"]["human_behavior"]
        
        # Browser settings
        self.browser_options = self.setup_browser_options()
        
    def setup_browser_options(self) -> Options:
        """Setup Chrome browser options"""
        options = Options()
        
        # Basic options
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # User agent
        options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # Window size
        options.add_argument('--window-size=1920,1080')
        
        # Disable images for faster loading (optional)
        # prefs = {"profile.managed_default_content_settings.images": 2}
        # options.add_experimental_option("prefs", prefs)
        
        return options
    
    async def initialize(self):
        """Initialize browser driver"""
        logger.info("Initializing browser automation...")
        
        try:
            # Setup ChromeDriver
            service = Service(ChromeDriverManager().install())
            
            # Create driver
            self.driver = webdriver.Chrome(service=service, options=self.browser_options)
            
            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # Setup wait and actions
            self.wait = WebDriverWait(self.driver, 10)
            self.actions = ActionChains(self.driver)
            
            logger.info("✓ Browser automation initialized")
            
        except Exception as e:
            logger.error(f"Browser initialization failed: {e}")
            raise
    
    async def login_to_gengo(self) -> bool:
        """Login to Gengo platform with human-like behavior"""
        logger.info("Logging into Gengo...")
        
        try:
            # Navigate to login page
            await self.human_navigate(self.config["gengo"]["login_url"])
            
            # Wait for page to load
            await self.random_delay(2, 4)
            
            # Find username field
            username_field = await self.wait_for_element(By.NAME, "email")
            if not username_field:
                logger.error("Username field not found")
                return False
            
            # Type username with human-like behavior
            await self.human_type(username_field, self.config["gengo"]["username"])
            
            # Find password field
            password_field = await self.wait_for_element(By.NAME, "password")
            if not password_field:
                logger.error("Password field not found")
                return False
            
            # Type password with human-like behavior
            await self.human_type(password_field, self.config["gengo"]["password"])
            
            # Find and click login button
            login_button = await self.wait_for_element(By.XPATH, "//button[@type='submit']")
            if not login_button:
                logger.error("Login button not found")
                return False
            
            await self.human_click(login_button)
            
            # Wait for login to complete
            await self.random_delay(3, 6)
            
            # Check if login was successful
            if "dashboard" in self.driver.current_url or "workbench" in self.driver.current_url:
                logger.info("✓ Successfully logged into Gengo")
                return True
            else:
                logger.error("Login failed - redirected to unexpected page")
                return False
                
        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False
    
    async def navigate_to_workbench(self) -> bool:
        """Navigate to Gengo workbench"""
        logger.info("Navigating to workbench...")
        
        try:
            # Navigate to workbench
            await self.human_navigate(self.config["gengo"]["workbench_url"])
            
            # Wait for page to load
            await self.random_delay(2, 4)
            
            # Check if we're on the workbench page
            if "workbench" in self.driver.current_url:
                logger.info("✓ Successfully navigated to workbench")
                return True
            else:
                logger.error("Failed to navigate to workbench")
                return False
                
        except Exception as e:
            logger.error(f"Navigation to workbench failed: {e}")
            return False
    
    async def find_available_jobs(self) -> List[Dict]:
        """Find available translation jobs"""
        logger.info("Searching for available jobs...")
        
        try:
            # Wait for jobs to load
            await self.random_delay(2, 4)
            
            # Look for job elements (this will need to be updated based on actual Gengo HTML structure)
            job_elements = self.driver.find_elements(By.CLASS_NAME, "job-item")
            
            jobs = []
            for element in job_elements:
                try:
                    job_data = await self.extract_job_data(element)
                    if job_data:
                        jobs.append(job_data)
                except Exception as e:
                    logger.warning(f"Failed to extract job data: {e}")
                    continue
            
            logger.info(f"Found {len(jobs)} available jobs")
            return jobs
            
        except Exception as e:
            logger.error(f"Failed to find jobs: {e}")
            return []
    
    async def extract_job_data(self, job_element) -> Optional[Dict]:
        """Extract data from a job element"""
        try:
            # Extract job information (this will need to be updated based on actual Gengo HTML structure)
            job_id = job_element.get_attribute("data-job-id")
            title = job_element.find_element(By.CLASS_NAME, "job-title").text
            source_lang = job_element.find_element(By.CLASS_NAME, "source-lang").text
            target_lang = job_element.find_element(By.CLASS_NAME, "target-lang").text
            word_count = job_element.find_element(By.CLASS_NAME, "word-count").text
            deadline = job_element.find_element(By.CLASS_NAME, "deadline").text
            
            return {
                "id": job_id,
                "title": title,
                "source_language": source_lang,
                "target_language": target_lang,
                "word_count": word_count,
                "deadline": deadline,
                "element": job_element
            }
            
        except Exception as e:
            logger.warning(f"Failed to extract job data: {e}")
            return None
    
    async def select_job(self, jobs: List[Dict], task) -> Optional[Dict]:
        """Select appropriate job for the translation task"""
        logger.info("Selecting appropriate job...")
        
        try:
            # Filter jobs based on language pair
            matching_jobs = [
                job for job in jobs 
                if (job["source_language"].lower() == task.source_language.lower() and
                    job["target_language"].lower() == task.target_language.lower())
            ]
            
            if not matching_jobs:
                logger.warning("No jobs match the language pair")
                return None
            
            # Select job with closest word count
            target_word_count = len(task.content.split())
            best_job = min(matching_jobs, 
                          key=lambda x: abs(int(x["word_count"]) - target_word_count))
            
            logger.info(f"Selected job: {best_job['id']}")
            return best_job
            
        except Exception as e:
            logger.error(f"Job selection failed: {e}")
            return None
    
    async def submit_translation(self, job: Dict, task, human_behavior) -> bool:
        """Submit translation with human-like behavior"""
        logger.info(f"Submitting translation for job: {job['id']}")
        
        try:
            # Click on the job to open it
            await self.human_click(job["element"])
            
            # Wait for job details to load
            await self.random_delay(2, 4)
            
            # Find translation text area
            text_area = await self.wait_for_element(By.CLASS_NAME, "translation-textarea")
            if not text_area:
                logger.error("Translation text area not found")
                return False
            
            # Clear existing content
            text_area.clear()
            await self.random_delay(0.5, 1.0)
            
            # Type translation with human-like behavior
            await self.human_type_translation(text_area, task.content, human_behavior)
            
            # Wait before submitting
            await self.random_delay(1, 3)
            
            # Find and click submit button
            submit_button = await self.wait_for_element(By.CLASS_NAME, "submit-translation")
            if not submit_button:
                logger.error("Submit button not found")
                return False
            
            await self.human_click(submit_button)
            
            # Wait for submission to complete
            await self.random_delay(3, 6)
            
            # Check if submission was successful
            success_indicator = await self.wait_for_element(By.CLASS_NAME, "success-message", timeout=10)
            if success_indicator:
                logger.info("✓ Translation submitted successfully")
                return True
            else:
                logger.error("Translation submission failed")
                return False
                
        except Exception as e:
            logger.error(f"Translation submission failed: {e}")
            return False
    
    async def human_navigate(self, url: str):
        """Navigate to URL with human-like behavior"""
        logger.debug(f"Navigating to: {url}")
        
        # Random delay before navigation
        await self.random_delay(1, 2)
        
        # Navigate to URL
        self.driver.get(url)
        
        # Random delay after navigation
        await self.random_delay(2, 4)
    
    async def human_click(self, element):
        """Click element with human-like behavior"""
        # Move to element first
        await self.human_move_to_element(element)
        
        # Random delay before clicking
        await self.random_delay(0.5, 1.5)
        
        # Click with slight randomness
        self.actions.move_to_element(element).click().perform()
        
        # Random delay after clicking
        await self.random_delay(0.5, 1.0)
    
    async def human_move_to_element(self, element):
        """Move to element with human-like behavior"""
        # Get element location
        location = element.location_once_scrolled_into_view
        
        # Add random offset
        offset_x = random.randint(-5, 5)
        offset_y = random.randint(-5, 5)
        
        # Move to element with offset
        self.actions.move_to_element_with_offset(element, offset_x, offset_y).perform()
        
        # Random delay
        await self.random_delay(0.2, 0.5)
    
    async def human_type(self, element, text: str):
        """Type text with human-like behavior"""
        # Clear existing content
        element.clear()
        await self.random_delay(0.2, 0.5)
        
        # Type character by character with random delays
        for char in text:
            element.send_keys(char)
            
            # Random typing delay
            typing_delay = random.uniform(
                self.behavior_config["typing_speed_min"] / 1000,
                self.behavior_config["typing_speed_max"] / 1000
            )
            await asyncio.sleep(typing_delay)
            
            # Occasional longer pause (thinking)
            if random.random() < 0.1:  # 10% chance
                await self.random_delay(0.5, 2.0)
    
    async def human_type_translation(self, element, text: str, human_behavior):
        """Type translation with advanced human-like behavior"""
        # Split text into sentences for more natural typing
        sentences = text.split('. ')
        
        for i, sentence in enumerate(sentences):
            # Add sentence ending if not present
            if not sentence.endswith('.') and i < len(sentences) - 1:
                sentence += '.'
            
            # Type sentence
            await self.human_type(element, sentence)
            
            # Pause between sentences (thinking/reading)
            if i < len(sentences) - 1:
                await self.random_delay(1, 3)
            
            # Occasional longer pause (reviewing)
            if random.random() < 0.2:  # 20% chance
                await self.random_delay(2, 5)
    
    async def wait_for_element(self, by: By, value: str, timeout: int = 10) -> Optional[object]:
        """Wait for element to be present and return it"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except Exception as e:
            logger.warning(f"Element not found: {by}={value}")
            return None
    
    async def random_delay(self, min_seconds: float, max_seconds: float):
        """Add random delay between actions"""
        delay = random.uniform(min_seconds, max_seconds)
        await asyncio.sleep(delay)
    
    async def scroll_page(self, direction: str = "down", amount: int = 3):
        """Scroll page with human-like behavior"""
        for _ in range(amount):
            if direction == "down":
                self.driver.execute_script("window.scrollBy(0, 300);")
            else:
                self.driver.execute_script("window.scrollBy(0, -300);")
            
            await self.random_delay(0.5, 1.5)
    
    async def take_screenshot(self, filename: str):
        """Take screenshot for debugging"""
        try:
            screenshot_path = f"/workspace/1A.Translation-Gengo/Logs/{filename}"
            self.driver.save_screenshot(screenshot_path)
            logger.info(f"Screenshot saved: {screenshot_path}")
        except Exception as e:
            logger.warning(f"Failed to take screenshot: {e}")
    
    async def cleanup(self):
        """Cleanup browser resources"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser cleanup completed")
            except Exception as e:
                logger.warning(f"Browser cleanup failed: {e}")