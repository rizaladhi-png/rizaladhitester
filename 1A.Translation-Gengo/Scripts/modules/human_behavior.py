#!/usr/bin/env python3
"""
Human Behavior Simulator Module
Simulates human-like behavior patterns for automation
"""

import random
import time
import asyncio
from typing import Dict, List, Tuple
from loguru import logger
import numpy as np

class HumanBehaviorSimulator:
    """Simulates human-like behavior patterns"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.behavior_config = config["gengo"]["human_behavior"]
        
        # Behavior patterns
        self.typing_patterns = self.load_typing_patterns()
        self.mouse_patterns = self.load_mouse_patterns()
        self.pause_patterns = self.load_pause_patterns()
        
        # User profile simulation
        self.user_profile = self.generate_user_profile()
        
    def load_typing_patterns(self) -> Dict:
        """Load realistic typing patterns"""
        return {
            "fast_typing": {
                "wpm_range": (60, 80),
                "error_rate": 0.02,
                "backspace_frequency": 0.05
            },
            "normal_typing": {
                "wpm_range": (40, 60),
                "error_rate": 0.03,
                "backspace_frequency": 0.08
            },
            "careful_typing": {
                "wpm_range": (20, 40),
                "error_rate": 0.01,
                "backspace_frequency": 0.02
            }
        }
    
    def load_mouse_patterns(self) -> Dict:
        """Load realistic mouse movement patterns"""
        return {
            "direct_movement": {
                "speed": "fast",
                "curvature": 0.1,
                "acceleration": "linear"
            },
            "natural_movement": {
                "speed": "medium",
                "curvature": 0.3,
                "acceleration": "ease_in_out"
            },
            "hesitant_movement": {
                "speed": "slow",
                "curvature": 0.5,
                "acceleration": "variable"
            }
        }
    
    def load_pause_patterns(self) -> Dict:
        """Load realistic pause patterns"""
        return {
            "thinking_pause": {
                "duration_range": (1, 5),
                "frequency": 0.15,
                "triggers": ["complex_words", "punctuation", "paragraph_breaks"]
            },
            "reading_pause": {
                "duration_range": (2, 8),
                "frequency": 0.25,
                "triggers": ["sentence_end", "paragraph_end"]
            },
            "distraction_pause": {
                "duration_range": (5, 30),
                "frequency": 0.05,
                "triggers": ["random"]
            }
    }
    
    def generate_user_profile(self) -> Dict:
        """Generate a consistent user profile"""
        return {
            "typing_style": random.choice(["fast_typing", "normal_typing", "careful_typing"]),
            "mouse_style": random.choice(["direct_movement", "natural_movement", "hesitant_movement"]),
            "attention_span": random.uniform(0.7, 1.0),
            "error_tendency": random.uniform(0.01, 0.05),
            "working_hours": self.generate_working_hours(),
            "break_patterns": self.generate_break_patterns()
        }
    
    def generate_working_hours(self) -> List[Tuple[int, int]]:
        """Generate realistic working hours"""
        # Simulate different work patterns
        patterns = [
            [(9, 17)],  # Standard 9-5
            [(8, 12), (13, 17)],  # With lunch break
            [(10, 14), (15, 19)],  # Later start
            [(7, 11), (12, 16)],  # Early start
        ]
        return random.choice(patterns)
    
    def generate_break_patterns(self) -> Dict:
        """Generate realistic break patterns"""
        return {
            "short_breaks": {
                "frequency": random.uniform(0.1, 0.2),  # 10-20% of time
                "duration_range": (30, 300)  # 30 seconds to 5 minutes
            },
            "long_breaks": {
                "frequency": random.uniform(0.02, 0.05),  # 2-5% of time
                "duration_range": (300, 1800)  # 5-30 minutes
            }
        }
    
    async def simulate_typing_behavior(self, text: str, element) -> float:
        """Simulate realistic typing behavior"""
        logger.debug("Simulating typing behavior...")
        
        typing_style = self.user_profile["typing_style"]
        pattern = self.typing_patterns[typing_style]
        
        # Calculate typing speed
        wpm = random.uniform(*pattern["wpm_range"])
        char_delay = 60 / (wpm * 5)  # Convert WPM to character delay
        
        # Add variation to typing speed
        char_delay *= random.uniform(0.8, 1.2)
        
        total_time = 0
        
        for i, char in enumerate(text):
            # Simulate typing the character
            element.send_keys(char)
            
            # Add character delay
            await asyncio.sleep(char_delay)
            total_time += char_delay
            
            # Simulate typing errors
            if random.random() < pattern["error_rate"]:
                await self.simulate_typing_error(element)
                total_time += char_delay * 2  # Extra time for correction
            
            # Simulate backspace corrections
            if random.random() < pattern["backspace_frequency"]:
                await self.simulate_backspace_correction(element)
                total_time += char_delay
            
            # Simulate thinking pauses
            if self.should_pause_for_thinking(char, i, text):
                pause_duration = await self.simulate_thinking_pause()
                total_time += pause_duration
        
        return total_time
    
    async def simulate_typing_error(self, element):
        """Simulate a typing error and correction"""
        # Type wrong character
        wrong_chars = "qwertyuiopasdfghjklzxcvbnm"
        wrong_char = random.choice(wrong_chars)
        element.send_keys(wrong_char)
        
        # Pause (realizing mistake)
        await asyncio.sleep(random.uniform(0.1, 0.3))
        
        # Backspace
        element.send_keys(Keys.BACKSPACE)
        
        # Pause (thinking about correct character)
        await asyncio.sleep(random.uniform(0.2, 0.5))
    
    async def simulate_backspace_correction(self, element):
        """Simulate backspace correction"""
        # Backspace
        element.send_keys(Keys.BACKSPACE)
        
        # Pause
        await asyncio.sleep(random.uniform(0.1, 0.3))
    
    def should_pause_for_thinking(self, char: str, position: int, text: str) -> bool:
        """Determine if should pause for thinking"""
        pause_patterns = self.pause_patterns["thinking_pause"]
        
        # Check triggers
        triggers = pause_patterns["triggers"]
        
        if "complex_words" in triggers and self.is_complex_word_context(char, position, text):
            return random.random() < pause_patterns["frequency"]
        
        if "punctuation" in triggers and char in ".,!?;:":
            return random.random() < pause_patterns["frequency"] * 0.5
        
        if "paragraph_breaks" in triggers and char == "\n":
            return random.random() < pause_patterns["frequency"]
        
        return False
    
    def is_complex_word_context(self, char: str, position: int, text: str) -> bool:
        """Check if we're in a complex word context"""
        # Look for long words or technical terms
        words = text.split()
        current_word_index = len(text[:position].split())
        
        if current_word_index < len(words):
            word = words[current_word_index]
            return len(word) > 8 or any(term in word.lower() for term in 
                                      ["technical", "professional", "implementation", "configuration"])
        
        return False
    
    async def simulate_thinking_pause(self) -> float:
        """Simulate a thinking pause"""
        pause_patterns = self.pause_patterns["thinking_pause"]
        duration = random.uniform(*pause_patterns["duration_range"])
        
        # Add some mouse movement during thinking
        if random.random() < 0.3:  # 30% chance
            await self.simulate_idle_mouse_movement()
        
        await asyncio.sleep(duration)
        return duration
    
    async def simulate_idle_mouse_movement(self):
        """Simulate idle mouse movement"""
        # This would be implemented with actual mouse movement
        # For now, just simulate the time
        await asyncio.sleep(random.uniform(0.5, 2.0))
    
    async def simulate_reading_behavior(self, text: str) -> float:
        """Simulate reading behavior before typing"""
        logger.debug("Simulating reading behavior...")
        
        # Calculate reading time based on text length and complexity
        word_count = len(text.split())
        reading_speed = random.uniform(200, 300)  # Words per minute
        
        # Adjust for complexity
        complexity_factor = self.calculate_text_complexity(text)
        reading_speed *= complexity_factor
        
        # Calculate base reading time
        reading_time = (word_count / reading_speed) * 60  # Convert to seconds
        
        # Add variation
        reading_time *= random.uniform(0.8, 1.5)
        
        # Simulate reading pauses
        pause_patterns = self.pause_patterns["reading_pause"]
        num_pauses = int(word_count / 20)  # Pause every ~20 words
        
        for _ in range(num_pauses):
            if random.random() < pause_patterns["frequency"]:
                pause_duration = random.uniform(*pause_patterns["duration_range"])
                reading_time += pause_duration
        
        await asyncio.sleep(reading_time)
        return reading_time
    
    def calculate_text_complexity(self, text: str) -> float:
        """Calculate text complexity factor"""
        # Simple complexity calculation
        words = text.split()
        
        # Average word length
        avg_word_length = sum(len(word) for word in words) / len(words) if words else 0
        
        # Long word ratio
        long_words = sum(1 for word in words if len(word) > 6)
        long_word_ratio = long_words / len(words) if words else 0
        
        # Technical term ratio
        technical_terms = ["API", "database", "algorithm", "implementation", "configuration"]
        tech_word_count = sum(1 for word in words if any(term in word.lower() for term in technical_terms))
        tech_ratio = tech_word_count / len(words) if words else 0
        
        # Calculate complexity factor
        complexity = 1.0
        complexity += (avg_word_length - 5) * 0.1  # Longer words = more complex
        complexity += long_word_ratio * 0.5  # More long words = more complex
        complexity += tech_ratio * 0.3  # Technical terms = more complex
        
        return max(0.5, min(2.0, complexity))  # Clamp between 0.5 and 2.0
    
    async def simulate_work_rhythm(self) -> Dict:
        """Simulate realistic work rhythm"""
        current_hour = time.localtime().tm_hour
        
        # Check if in working hours
        in_working_hours = any(
            start <= current_hour <= end 
            for start, end in self.user_profile["working_hours"]
        )
        
        if not in_working_hours:
            return {
                "activity_level": 0.1,
                "error_rate_multiplier": 2.0,
                "pause_frequency_multiplier": 3.0
            }
        
        # Simulate energy levels throughout the day
        if 9 <= current_hour <= 11:  # Morning peak
            activity_level = random.uniform(0.8, 1.0)
        elif 14 <= current_hour <= 16:  # Afternoon peak
            activity_level = random.uniform(0.7, 0.9)
        elif 11 <= current_hour <= 13:  # Pre-lunch dip
            activity_level = random.uniform(0.5, 0.7)
        elif 16 <= current_hour <= 18:  # End of day
            activity_level = random.uniform(0.4, 0.6)
        else:
            activity_level = random.uniform(0.6, 0.8)
        
        return {
            "activity_level": activity_level,
            "error_rate_multiplier": 2.0 - activity_level,
            "pause_frequency_multiplier": 2.0 - activity_level
        }
    
    async def simulate_break_behavior(self) -> bool:
        """Simulate taking a break"""
        break_patterns = self.user_profile["break_patterns"]
        
        # Check for short break
        if random.random() < break_patterns["short_breaks"]["frequency"]:
            duration = random.uniform(*break_patterns["short_breaks"]["duration_range"])
            logger.info(f"Taking short break for {duration:.1f} seconds")
            await asyncio.sleep(duration)
            return True
        
        # Check for long break
        if random.random() < break_patterns["long_breaks"]["frequency"]:
            duration = random.uniform(*break_patterns["long_breaks"]["duration_range"])
            logger.info(f"Taking long break for {duration:.1f} seconds")
            await asyncio.sleep(duration)
            return True
        
        return False
    
    async def simulate_distraction(self) -> float:
        """Simulate getting distracted"""
        distraction_patterns = self.pause_patterns["distraction_pause"]
        
        if random.random() < distraction_patterns["frequency"]:
            duration = random.uniform(*distraction_patterns["duration_range"])
            logger.info(f"Simulating distraction for {duration:.1f} seconds")
            await asyncio.sleep(duration)
            return duration
        
        return 0.0
    
    def get_behavior_modifiers(self) -> Dict:
        """Get current behavior modifiers based on time and user profile"""
        work_rhythm = asyncio.run(self.simulate_work_rhythm())
        
        return {
            "typing_speed_multiplier": work_rhythm["activity_level"],
            "error_rate_multiplier": work_rhythm["error_rate_multiplier"],
            "pause_frequency_multiplier": work_rhythm["pause_frequency_multiplier"],
            "attention_level": work_rhythm["activity_level"]
        }
    
    async def simulate_realistic_session(self, duration_minutes: int = 30):
        """Simulate a realistic work session"""
        logger.info(f"Starting realistic session simulation for {duration_minutes} minutes")
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        
        while time.time() < end_time:
            # Simulate work activity
            work_duration = random.uniform(5, 15)  # 5-15 minutes of work
            await asyncio.sleep(work_duration)
            
            # Check for break
            if await self.simulate_break_behavior():
                continue
            
            # Check for distraction
            await self.simulate_distraction()
            
            # Update behavior modifiers
            modifiers = self.get_behavior_modifiers()
            
            # Log session progress
            elapsed = (time.time() - start_time) / 60
            logger.info(f"Session progress: {elapsed:.1f}/{duration_minutes} minutes")
        
        logger.info("Realistic session simulation completed")