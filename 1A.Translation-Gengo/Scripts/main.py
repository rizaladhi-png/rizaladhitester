#!/usr/bin/env python3
"""
Main translation automation script for 1A.Translation-Gengo
Handles the complete translation workflow with human-like behavior
"""

import os
import sys
import json
import time
import random
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from loguru import logger

# Add modules directory to path
sys.path.append(str(Path(__file__).parent / "modules"))

from translation_engine import TranslationEngine
from browser_automation import BrowserAutomation
from file_processor import FileProcessor
from quality_controller import QualityController
from human_behavior import HumanBehaviorSimulator
from database_manager import DatabaseManager

@dataclass
class TranslationTask:
    """Represents a translation task"""
    id: str
    source_file: Path
    target_file: Path
    source_language: str
    target_language: str
    content: str
    metadata: Dict
    status: str = "pending"
    confidence_score: float = 0.0
    processing_time: float = 0.0

class TranslationAutomation:
    """Main automation class for Gengo translation tasks"""
    
    def __init__(self, config_path: Optional[Path] = None):
        self.base_dir = Path(__file__).parent.parent
        self.config_path = config_path or self.base_dir / "Config" / "config.json"
        self.config = self.load_config()
        self.setup_logging()
        
        # Initialize components
        self.translation_engine = TranslationEngine(self.config)
        self.browser_automation = BrowserAutomation(self.config)
        self.file_processor = FileProcessor(self.config)
        self.quality_controller = QualityController(self.config)
        self.human_behavior = HumanBehaviorSimulator(self.config)
        self.database = DatabaseManager(self.config)
        
        # Task management
        self.active_tasks: List[TranslationTask] = []
        self.completed_tasks: List[TranslationTask] = []
        
    def load_config(self) -> Dict:
        """Load configuration from JSON file"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {self.config_path}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in config file: {e}")
            sys.exit(1)
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_dir = self.base_dir / "Logs"
        log_dir.mkdir(exist_ok=True)
        
        logger.remove()
        logger.add(
            log_dir / "translation.log",
            level=self.config["logging"]["level"],
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
            rotation=f"{self.config['logging']['max_file_size_mb']} MB",
            retention=self.config["logging"]["backup_count"]
        )
        
        if self.config["logging"]["console_output"]:
            logger.add(
                sys.stdout,
                level="INFO",
                format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}"
            )
    
    async def process_input_files(self) -> List[TranslationTask]:
        """Process all files in the Input directory"""
        logger.info("Processing input files...")
        
        input_dir = self.base_dir / "Input"
        if not input_dir.exists():
            logger.warning("Input directory not found, creating...")
            input_dir.mkdir(exist_ok=True)
            return []
        
        tasks = []
        supported_formats = self.config["file_processing"]["supported_formats"]
        
        for file_path in input_dir.iterdir():
            if file_path.is_file():
                file_ext = file_path.suffix.lower()
                
                # Check if file format is supported
                is_supported = any(
                    file_ext in formats 
                    for formats in supported_formats.values()
                )
                
                if not is_supported:
                    logger.warning(f"Unsupported file format: {file_ext}")
                    continue
                
                # Check file size
                file_size_mb = file_path.stat().st_size / (1024 * 1024)
                max_size = self.config["file_processing"]["max_file_size_mb"]
                
                if file_size_mb > max_size:
                    logger.warning(f"File too large: {file_path.name} ({file_size_mb:.1f}MB)")
                    continue
                
                # Create translation task
                task = await self.create_translation_task(file_path)
                if task:
                    tasks.append(task)
                    logger.info(f"Created task for: {file_path.name}")
        
        logger.info(f"Created {len(tasks)} translation tasks")
        return tasks
    
    async def create_translation_task(self, file_path: Path) -> Optional[TranslationTask]:
        """Create a translation task from a file"""
        try:
            # Extract content from file
            content, metadata = await self.file_processor.process_file(file_path)
            
            if not content:
                logger.warning(f"No content extracted from: {file_path.name}")
                return None
            
            # Generate task ID
            task_id = f"task_{int(time.time())}_{random.randint(1000, 9999)}"
            
            # Create target file path
            output_dir = self.base_dir / "Output"
            output_dir.mkdir(exist_ok=True)
            target_file = output_dir / f"translated_{file_path.name}"
            
            # Create task
            task = TranslationTask(
                id=task_id,
                source_file=file_path,
                target_file=target_file,
                source_language=self.config["translation"]["source_language"],
                target_language=self.config["translation"]["target_language"],
                content=content,
                metadata=metadata
            )
            
            return task
            
        except Exception as e:
            logger.error(f"Failed to create task for {file_path.name}: {e}")
            return None
    
    async def execute_translation_task(self, task: TranslationTask) -> bool:
        """Execute a single translation task"""
        logger.info(f"Starting translation task: {task.id}")
        start_time = time.time()
        
        try:
            # Update task status
            task.status = "processing"
            
            # Step 1: Pre-process content
            logger.info("Pre-processing content...")
            processed_content = await self.translation_engine.preprocess_content(
                task.content, task.source_language
            )
            
            # Step 2: Translate content
            logger.info("Translating content...")
            translated_content = await self.translation_engine.translate_content(
                processed_content,
                task.source_language,
                task.target_language
            )
            
            # Step 3: Post-process translation
            logger.info("Post-processing translation...")
            final_content = await self.translation_engine.postprocess_content(
                translated_content, task.target_language
            )
            
            # Step 4: Quality control
            logger.info("Running quality control...")
            quality_result = await self.quality_controller.assess_quality(
                task.content, final_content, task.source_language, task.target_language
            )
            
            task.confidence_score = quality_result["confidence_score"]
            
            # Check if quality meets threshold
            quality_threshold = self.config["translation"]["quality_threshold"]
            if task.confidence_score < quality_threshold:
                logger.warning(f"Quality below threshold: {task.confidence_score:.3f} < {quality_threshold}")
                
                # Attempt to improve translation
                improved_content = await self.translation_engine.improve_translation(
                    task.content, final_content, quality_result
                )
                
                if improved_content:
                    final_content = improved_content
                    # Re-assess quality
                    quality_result = await self.quality_controller.assess_quality(
                        task.content, final_content, task.source_language, task.target_language
                    )
                    task.confidence_score = quality_result["confidence_score"]
            
            # Step 5: Save translated content
            logger.info("Saving translated content...")
            await self.file_processor.save_translated_content(
                final_content, task.target_file, task.metadata
            )
            
            # Update task status
            task.status = "completed"
            task.processing_time = time.time() - start_time
            
            # Save to database
            await self.database.save_task_result(task, quality_result)
            
            logger.info(f"Task completed: {task.id} (Quality: {task.confidence_score:.3f}, Time: {task.processing_time:.1f}s)")
            return True
            
        except Exception as e:
            logger.error(f"Task failed: {task.id} - {e}")
            task.status = "failed"
            task.processing_time = time.time() - start_time
            return False
    
    async def submit_to_gengo(self, task: TranslationTask) -> bool:
        """Submit completed translation to Gengo platform"""
        logger.info(f"Submitting to Gengo: {task.id}")
        
        try:
            # Login to Gengo
            await self.browser_automation.login_to_gengo()
            
            # Navigate to workbench
            await self.browser_automation.navigate_to_workbench()
            
            # Find available jobs
            jobs = await self.browser_automation.find_available_jobs()
            
            if not jobs:
                logger.warning("No available jobs found")
                return False
            
            # Select appropriate job
            selected_job = await self.browser_automation.select_job(jobs, task)
            
            if not selected_job:
                logger.warning("No suitable job found")
                return False
            
            # Submit translation with human-like behavior
            success = await self.browser_automation.submit_translation(
                selected_job, task, self.human_behavior
            )
            
            if success:
                logger.info(f"Successfully submitted: {task.id}")
                return True
            else:
                logger.error(f"Failed to submit: {task.id}")
                return False
                
        except Exception as e:
            logger.error(f"Gengo submission failed: {e}")
            return False
    
    async def run_automation_cycle(self):
        """Run a complete automation cycle"""
        logger.info("Starting automation cycle...")
        
        try:
            # Step 1: Process input files
            tasks = await self.process_input_files()
            
            if not tasks:
                logger.info("No tasks to process")
                return
            
            # Step 2: Execute translation tasks
            max_concurrent = self.config["system"]["max_concurrent_tasks"]
            semaphore = asyncio.Semaphore(max_concurrent)
            
            async def process_task_with_semaphore(task):
                async with semaphore:
                    return await self.execute_translation_task(task)
            
            # Process tasks concurrently
            results = await asyncio.gather(
                *[process_task_with_semaphore(task) for task in tasks],
                return_exceptions=True
            )
            
            # Step 3: Submit completed tasks to Gengo
            completed_tasks = [task for task, result in zip(tasks, results) 
                             if isinstance(result, bool) and result]
            
            for task in completed_tasks:
                if task.status == "completed":
                    await self.submit_to_gengo(task)
            
            # Step 4: Update statistics
            await self.update_statistics(tasks, results)
            
            logger.info("Automation cycle completed")
            
        except Exception as e:
            logger.error(f"Automation cycle failed: {e}")
    
    async def update_statistics(self, tasks: List[TranslationTask], results: List):
        """Update system statistics"""
        successful_tasks = sum(1 for result in results if isinstance(result, bool) and result)
        total_tasks = len(tasks)
        success_rate = successful_tasks / total_tasks if total_tasks > 0 else 0
        
        avg_quality = sum(task.confidence_score for task in tasks if task.status == "completed") / successful_tasks if successful_tasks > 0 else 0
        avg_time = sum(task.processing_time for task in tasks if task.status == "completed") / successful_tasks if successful_tasks > 0 else 0
        
        stats = {
            "timestamp": time.time(),
            "total_tasks": total_tasks,
            "successful_tasks": successful_tasks,
            "success_rate": success_rate,
            "average_quality": avg_quality,
            "average_processing_time": avg_time
        }
        
        await self.database.save_statistics(stats)
        logger.info(f"Statistics: {successful_tasks}/{total_tasks} tasks completed ({success_rate:.1%} success rate)")
    
    async def run(self):
        """Main run method"""
        logger.info("Starting 1A.Translation-Gengo automation system...")
        
        try:
            # Initialize components
            await self.translation_engine.initialize()
            await self.database.initialize()
            
            # Run automation cycle
            await self.run_automation_cycle()
            
            # Cleanup
            await self.browser_automation.cleanup()
            await self.database.close()
            
            logger.info("Automation system completed successfully")
            
        except KeyboardInterrupt:
            logger.info("Automation interrupted by user")
        except Exception as e:
            logger.error(f"Automation failed: {e}")
            raise

def main():
    """Main entry point"""
    automation = TranslationAutomation()
    asyncio.run(automation.run())

if __name__ == "__main__":
    main()