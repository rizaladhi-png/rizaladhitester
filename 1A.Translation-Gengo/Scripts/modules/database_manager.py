#!/usr/bin/env python3
"""
Database Manager Module
Handles database operations for translation tasks and statistics
"""

import sqlite3
import json
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Any
from loguru import logger
from datetime import datetime, timedelta

class DatabaseManager:
    """Manages database operations for translation system"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.db_path = Path(config["database"]["path"])
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = None
        
    async def initialize(self):
        """Initialize database connection and create tables"""
        logger.info("Initializing database...")
        
        try:
            # Create database connection
            self.connection = sqlite3.connect(str(self.db_path))
            self.connection.row_factory = sqlite3.Row
            
            # Create tables
            await self.create_tables()
            
            logger.info("✓ Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise
    
    async def create_tables(self):
        """Create database tables"""
        cursor = self.connection.cursor()
        
        # Translation tasks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS translation_tasks (
                id TEXT PRIMARY KEY,
                source_file TEXT NOT NULL,
                target_file TEXT NOT NULL,
                source_language TEXT NOT NULL,
                target_language TEXT NOT NULL,
                content_length INTEGER NOT NULL,
                status TEXT NOT NULL,
                confidence_score REAL,
                processing_time REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                metadata TEXT
            )
        """)
        
        # Quality assessments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quality_assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id TEXT NOT NULL,
                confidence_score REAL NOT NULL,
                meets_threshold BOOLEAN NOT NULL,
                issues TEXT,
                suggestions TEXT,
                detailed_scores TEXT,
                assessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES translation_tasks (id)
            )
        """)
        
        # Statistics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_tasks INTEGER NOT NULL,
                successful_tasks INTEGER NOT NULL,
                success_rate REAL NOT NULL,
                average_quality REAL NOT NULL,
                average_processing_time REAL NOT NULL,
                data TEXT
            )
        """)
        
        # Glossary table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS glossary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_term TEXT NOT NULL,
                target_term TEXT NOT NULL,
                source_language TEXT NOT NULL,
                target_language TEXT NOT NULL,
                context TEXT,
                confidence REAL DEFAULT 1.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(source_term, source_language, target_language)
            )
        """)
        
        # Translation history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS translation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_text TEXT NOT NULL,
                target_text TEXT NOT NULL,
                source_language TEXT NOT NULL,
                target_language TEXT NOT NULL,
                provider TEXT NOT NULL,
                confidence_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes for better performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON translation_tasks (status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_created ON translation_tasks (created_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_quality_task ON quality_assessments (task_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_glossary_lookup ON glossary (source_term, source_language, target_language)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_history_lookup ON translation_history (source_text, source_language, target_language)")
        
        self.connection.commit()
        logger.info("✓ Database tables created")
    
    async def save_task_result(self, task, quality_result: Dict):
        """Save translation task result to database"""
        try:
            cursor = self.connection.cursor()
            
            # Insert or update task
            cursor.execute("""
                INSERT OR REPLACE INTO translation_tasks 
                (id, source_file, target_file, source_language, target_language, 
                 content_length, status, confidence_score, processing_time, 
                 completed_at, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                task.id,
                str(task.source_file),
                str(task.target_file),
                task.source_language,
                task.target_language,
                len(task.content),
                task.status,
                task.confidence_score,
                task.processing_time,
                datetime.now().isoformat() if task.status == "completed" else None,
                json.dumps(task.metadata)
            ))
            
            # Save quality assessment
            if quality_result:
                cursor.execute("""
                    INSERT INTO quality_assessments 
                    (task_id, confidence_score, meets_threshold, issues, suggestions, detailed_scores)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    task.id,
                    quality_result.get("confidence_score", 0.0),
                    quality_result.get("meets_threshold", False),
                    json.dumps(quality_result.get("issues", [])),
                    json.dumps(quality_result.get("suggestions", [])),
                    json.dumps(quality_result.get("detailed_scores", {}))
                ))
            
            self.connection.commit()
            logger.debug(f"Saved task result: {task.id}")
            
        except Exception as e:
            logger.error(f"Failed to save task result: {e}")
            self.connection.rollback()
    
    async def save_statistics(self, stats: Dict):
        """Save system statistics"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute("""
                INSERT INTO statistics 
                (total_tasks, successful_tasks, success_rate, average_quality, 
                 average_processing_time, data)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                stats.get("total_tasks", 0),
                stats.get("successful_tasks", 0),
                stats.get("success_rate", 0.0),
                stats.get("average_quality", 0.0),
                stats.get("average_processing_time", 0.0),
                json.dumps(stats)
            ))
            
            self.connection.commit()
            logger.debug("Statistics saved")
            
        except Exception as e:
            logger.error(f"Failed to save statistics: {e}")
            self.connection.rollback()
    
    async def get_task_history(self, limit: int = 100) -> List[Dict]:
        """Get translation task history"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute("""
                SELECT t.*, q.confidence_score as quality_score, q.meets_threshold
                FROM translation_tasks t
                LEFT JOIN quality_assessments q ON t.id = q.task_id
                ORDER BY t.created_at DESC
                LIMIT ?
            """, (limit,))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get task history: {e}")
            return []
    
    async def get_statistics(self, days: int = 30) -> Dict:
        """Get system statistics for the last N days"""
        try:
            cursor = self.connection.cursor()
            
            # Get date range
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            # Get task statistics
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_tasks,
                    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as successful_tasks,
                    AVG(confidence_score) as average_quality,
                    AVG(processing_time) as average_processing_time
                FROM translation_tasks
                WHERE created_at >= ? AND created_at <= ?
            """, (start_date.isoformat(), end_date.isoformat()))
            
            task_stats = cursor.fetchone()
            
            # Get quality statistics
            cursor.execute("""
                SELECT 
                    AVG(confidence_score) as average_confidence,
                    SUM(CASE WHEN meets_threshold THEN 1 ELSE 0 END) as quality_passed,
                    COUNT(*) as total_assessments
                FROM quality_assessments qa
                JOIN translation_tasks t ON qa.task_id = t.id
                WHERE t.created_at >= ? AND t.created_at <= ?
            """, (start_date.isoformat(), end_date.isoformat()))
            
            quality_stats = cursor.fetchone()
            
            # Calculate success rate
            total_tasks = task_stats['total_tasks'] or 0
            successful_tasks = task_stats['successful_tasks'] or 0
            success_rate = successful_tasks / total_tasks if total_tasks > 0 else 0
            
            return {
                "period_days": days,
                "total_tasks": total_tasks,
                "successful_tasks": successful_tasks,
                "success_rate": success_rate,
                "average_quality": task_stats['average_quality'] or 0.0,
                "average_processing_time": task_stats['average_processing_time'] or 0.0,
                "quality_passed": quality_stats['quality_passed'] or 0,
                "total_assessments": quality_stats['total_assessments'] or 0
            }
            
        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            return {}
    
    async def add_glossary_entry(self, source_term: str, target_term: str, 
                               source_lang: str, target_lang: str, 
                               context: str = "", confidence: float = 1.0):
        """Add entry to translation glossary"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO glossary 
                (source_term, target_term, source_language, target_language, 
                 context, confidence, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (source_term, target_term, source_lang, target_lang, context, confidence))
            
            self.connection.commit()
            logger.debug(f"Added glossary entry: {source_term} -> {target_term}")
            
        except Exception as e:
            logger.error(f"Failed to add glossary entry: {e}")
            self.connection.rollback()
    
    async def get_glossary_entry(self, source_term: str, source_lang: str, 
                               target_lang: str) -> Optional[Dict]:
        """Get glossary entry for a term"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute("""
                SELECT * FROM glossary 
                WHERE source_term = ? AND source_language = ? AND target_language = ?
                ORDER BY confidence DESC, updated_at DESC
                LIMIT 1
            """, (source_term, source_lang, target_lang))
            
            row = cursor.fetchone()
            return dict(row) if row else None
            
        except Exception as e:
            logger.error(f"Failed to get glossary entry: {e}")
            return None
    
    async def save_translation_history(self, source_text: str, target_text: str,
                                     source_lang: str, target_lang: str,
                                     provider: str, confidence_score: float = None):
        """Save translation to history for learning"""
        try:
            cursor = self.connection.cursor()
            
            cursor.execute("""
                INSERT INTO translation_history 
                (source_text, target_text, source_language, target_language, 
                 provider, confidence_score)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (source_text, target_text, source_lang, target_lang, provider, confidence_score))
            
            self.connection.commit()
            
        except Exception as e:
            logger.error(f"Failed to save translation history: {e}")
            self.connection.rollback()
    
    async def get_similar_translations(self, source_text: str, source_lang: str, 
                                     target_lang: str, limit: int = 5) -> List[Dict]:
        """Get similar translations from history"""
        try:
            cursor = self.connection.cursor()
            
            # Simple similarity search (in practice, you'd use more sophisticated methods)
            cursor.execute("""
                SELECT * FROM translation_history 
                WHERE source_language = ? AND target_language = ?
                AND source_text LIKE ?
                ORDER BY confidence_score DESC
                LIMIT ?
            """, (source_lang, target_lang, f"%{source_text[:50]}%", limit))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get similar translations: {e}")
            return []
    
    async def cleanup_old_data(self, days_to_keep: int = 90):
        """Clean up old data to maintain database performance"""
        try:
            cursor = self.connection.cursor()
            
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            
            # Clean up old translation history
            cursor.execute("""
                DELETE FROM translation_history 
                WHERE created_at < ?
            """, (cutoff_date.isoformat(),))
            
            deleted_history = cursor.rowcount
            
            # Clean up old statistics
            cursor.execute("""
                DELETE FROM statistics 
                WHERE timestamp < ?
            """, (cutoff_date.isoformat(),))
            
            deleted_stats = cursor.rowcount
            
            self.connection.commit()
            
            logger.info(f"Cleaned up {deleted_history} history records and {deleted_stats} statistics records")
            
        except Exception as e:
            logger.error(f"Failed to cleanup old data: {e}")
            self.connection.rollback()
    
    async def backup_database(self, backup_path: Path):
        """Create database backup"""
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Database backed up to: {backup_path}")
            
        except Exception as e:
            logger.error(f"Failed to backup database: {e}")
    
    async def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")