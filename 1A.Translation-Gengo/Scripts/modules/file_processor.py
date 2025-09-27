#!/usr/bin/env python3
"""
File Processor Module
Handles various file formats for translation processing
"""

import os
import asyncio
import aiofiles
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from loguru import logger
import mimetypes

# Document processing
from docx import Document
from PyPDF2 import PdfReader
import pandas as pd
from pptx import Presentation

# Image processing
from PIL import Image
import pytesseract

# Audio processing
import speech_recognition as sr
from pydub import AudioSegment

# Video processing
from moviepy.editor import VideoFileClip

# Text processing
import re
import html
from bs4 import BeautifulSoup

class FileProcessor:
    """Handles processing of various file formats for translation"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.supported_formats = config["file_processing"]["supported_formats"]
        self.max_file_size = config["file_processing"]["max_file_size_mb"] * 1024 * 1024
        
        # Initialize processors
        self.text_processor = TextProcessor()
        self.document_processor = DocumentProcessor()
        self.image_processor = ImageProcessor()
        self.audio_processor = AudioProcessor()
        self.video_processor = VideoProcessor()
        
    async def process_file(self, file_path: Path) -> Tuple[str, Dict]:
        """Process a file and extract translatable content"""
        logger.info(f"Processing file: {file_path.name}")
        
        try:
            # Check file size
            file_size = file_path.stat().st_size
            if file_size > self.max_file_size:
                raise ValueError(f"File too large: {file_size / (1024*1024):.1f}MB")
            
            # Determine file type
            file_type = self.detect_file_type(file_path)
            logger.debug(f"Detected file type: {file_type}")
            
            # Process based on file type
            if file_type == "text":
                content, metadata = await self.process_text_file(file_path)
            elif file_type == "document":
                content, metadata = await self.process_document_file(file_path)
            elif file_type == "image":
                content, metadata = await self.process_image_file(file_path)
            elif file_type == "audio":
                content, metadata = await self.process_audio_file(file_path)
            elif file_type == "video":
                content, metadata = await self.process_video_file(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            # Add file metadata
            metadata.update({
                "file_name": file_path.name,
                "file_size": file_size,
                "file_type": file_type,
                "processing_timestamp": asyncio.get_event_loop().time()
            })
            
            logger.info(f"Successfully processed {file_path.name}: {len(content)} characters")
            return content, metadata
            
        except Exception as e:
            logger.error(f"Failed to process {file_path.name}: {e}")
            return "", {}
    
    def detect_file_type(self, file_path: Path) -> str:
        """Detect file type based on extension and content"""
        extension = file_path.suffix.lower()
        
        # Check supported formats
        for file_type, extensions in self.supported_formats.items():
            if extension in extensions:
                return file_type
        
        # Try MIME type detection
        mime_type, _ = mimetypes.guess_type(str(file_path))
        if mime_type:
            if mime_type.startswith('text/'):
                return "text"
            elif mime_type.startswith('image/'):
                return "image"
            elif mime_type.startswith('audio/'):
                return "audio"
            elif mime_type.startswith('video/'):
                return "video"
        
        return "unknown"
    
    async def process_text_file(self, file_path: Path) -> Tuple[str, Dict]:
        """Process plain text files"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                content = await f.read()
            
            # Clean and normalize content
            content = self.text_processor.clean_text(content)
            
            metadata = {
                "encoding": "utf-8",
                "line_count": len(content.splitlines()),
                "word_count": len(content.split())
            }
            
            return content, metadata
            
        except UnicodeDecodeError:
            # Try with different encodings
            for encoding in ['latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    async with aiofiles.open(file_path, 'r', encoding=encoding) as f:
                        content = await f.read()
                    
                    content = self.text_processor.clean_text(content)
                    metadata = {"encoding": encoding}
                    return content, metadata
                    
                except UnicodeDecodeError:
                    continue
            
            raise ValueError("Could not decode file with any supported encoding")
    
    async def process_document_file(self, file_path: Path) -> Tuple[str, Dict]:
        """Process document files (DOCX, PDF, PPTX, etc.)"""
        extension = file_path.suffix.lower()
        
        if extension == '.docx':
            return await self.document_processor.process_docx(file_path)
        elif extension == '.pdf':
            return await self.document_processor.process_pdf(file_path)
        elif extension == '.pptx':
            return await self.document_processor.process_pptx(file_path)
        elif extension in ['.xlsx', '.xls']:
            return await self.document_processor.process_excel(file_path)
        else:
            raise ValueError(f"Unsupported document format: {extension}")
    
    async def process_image_file(self, file_path: Path) -> Tuple[str, Dict]:
        """Process image files using OCR"""
        return await self.image_processor.process_image(file_path)
    
    async def process_audio_file(self, file_path: Path) -> Tuple[str, Dict]:
        """Process audio files using speech recognition"""
        return await self.audio_processor.process_audio(file_path)
    
    async def process_video_file(self, file_path: Path) -> Tuple[str, Dict]:
        """Process video files (extract audio and text)"""
        return await self.video_processor.process_video(file_path)
    
    async def save_translated_content(self, content: str, output_path: Path, metadata: Dict):
        """Save translated content back to file"""
        logger.info(f"Saving translated content to: {output_path.name}")
        
        try:
            file_type = metadata.get("file_type", "text")
            
            if file_type == "text":
                await self.save_text_file(content, output_path, metadata)
            elif file_type == "document":
                await self.save_document_file(content, output_path, metadata)
            elif file_type == "image":
                await self.save_image_file(content, output_path, metadata)
            else:
                # Default to text file
                await self.save_text_file(content, output_path, metadata)
            
            logger.info(f"Successfully saved translated content")
            
        except Exception as e:
            logger.error(f"Failed to save translated content: {e}")
            raise
    
    async def save_text_file(self, content: str, output_path: Path, metadata: Dict):
        """Save content as text file"""
        encoding = metadata.get("encoding", "utf-8")
        
        async with aiofiles.open(output_path, 'w', encoding=encoding) as f:
            await f.write(content)
    
    async def save_document_file(self, content: str, output_path: Path, metadata: Dict):
        """Save content as document file"""
        # For now, save as text file with .txt extension
        # In a full implementation, you would reconstruct the original document format
        text_path = output_path.with_suffix('.txt')
        await self.save_text_file(content, text_path, metadata)

class TextProcessor:
    """Handles text processing and cleaning"""
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Fix common encoding issues
        text = text.replace('â€™', "'").replace('â€œ', '"').replace('â€', '"')
        
        # Remove control characters
        text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
        
        return text.strip()
    
    def extract_sentences(self, text: str) -> List[str]:
        """Extract sentences from text"""
        # Simple sentence splitting
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def preserve_formatting(self, text: str) -> str:
        """Preserve important formatting elements"""
        # Mark placeholders for special elements
        text = re.sub(r'<([^>]+)>', r'<PLACEHOLDER_TAG_\1>', text)
        text = re.sub(r'\[([^\]]+)\]', r'<PLACEHOLDER_BRACKET_\1>', text)
        text = re.sub(r'\{([^}]+)\}', r'<PLACEHOLDER_BRACE_\1>', text)
        
        return text
    
    def restore_formatting(self, text: str) -> str:
        """Restore formatting elements"""
        text = re.sub(r'<PLACEHOLDER_TAG_([^>]+)>', r'<\1>', text)
        text = re.sub(r'<PLACEHOLDER_BRACKET_([^>]+)>', r'[\1]', text)
        text = re.sub(r'<PLACEHOLDER_BRACE_([^>]+)>', r'{\1}', text)
        
        return text

class DocumentProcessor:
    """Handles document file processing"""
    
    async def process_docx(self, file_path: Path) -> Tuple[str, Dict]:
        """Process DOCX files"""
        try:
            doc = Document(file_path)
            
            content_parts = []
            metadata = {
                "paragraph_count": 0,
                "table_count": 0,
                "image_count": 0
            }
            
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    content_parts.append(paragraph.text)
                    metadata["paragraph_count"] += 1
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text)
                    if row_text:
                        content_parts.append(" | ".join(row_text))
                metadata["table_count"] += 1
            
            content = "\n".join(content_parts)
            
            return content, metadata
            
        except Exception as e:
            logger.error(f"Failed to process DOCX file: {e}")
            return "", {}
    
    async def process_pdf(self, file_path: Path) -> Tuple[str, Dict]:
        """Process PDF files"""
        try:
            reader = PdfReader(file_path)
            
            content_parts = []
            metadata = {
                "page_count": len(reader.pages),
                "total_pages": len(reader.pages)
            }
            
            for page_num, page in enumerate(reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        content_parts.append(f"[Page {page_num + 1}]\n{page_text}")
                except Exception as e:
                    logger.warning(f"Failed to extract text from page {page_num + 1}: {e}")
            
            content = "\n\n".join(content_parts)
            
            return content, metadata
            
        except Exception as e:
            logger.error(f"Failed to process PDF file: {e}")
            return "", {}
    
    async def process_pptx(self, file_path: Path) -> Tuple[str, Dict]:
        """Process PPTX files"""
        try:
            prs = Presentation(file_path)
            
            content_parts = []
            metadata = {
                "slide_count": len(prs.slides),
                "total_slides": len(prs.slides)
            }
            
            for slide_num, slide in enumerate(prs.slides):
                slide_text = []
                
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_text.append(shape.text)
                
                if slide_text:
                    content_parts.append(f"[Slide {slide_num + 1}]\n" + "\n".join(slide_text))
            
            content = "\n\n".join(content_parts)
            
            return content, metadata
            
        except Exception as e:
            logger.error(f"Failed to process PPTX file: {e}")
            return "", {}
    
    async def process_excel(self, file_path: Path) -> Tuple[str, Dict]:
        """Process Excel files"""
        try:
            # Read Excel file
            df = pd.read_excel(file_path, sheet_name=None)
            
            content_parts = []
            metadata = {
                "sheet_count": len(df),
                "total_sheets": len(df)
            }
            
            for sheet_name, sheet_df in df.items():
                # Convert DataFrame to text
                sheet_text = sheet_df.to_string(index=False)
                if sheet_text.strip():
                    content_parts.append(f"[Sheet: {sheet_name}]\n{sheet_text}")
            
            content = "\n\n".join(content_parts)
            
            return content, metadata
            
        except Exception as e:
            logger.error(f"Failed to process Excel file: {e}")
            return "", {}

class ImageProcessor:
    """Handles image file processing using OCR"""
    
    async def process_image(self, file_path: Path) -> Tuple[str, Dict]:
        """Process image files using OCR"""
        try:
            # Open image
            image = Image.open(file_path)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Perform OCR
            text = pytesseract.image_to_string(image, lang='eng+chi_sim')
            
            metadata = {
                "image_size": image.size,
                "image_mode": image.mode,
                "ocr_confidence": self.get_ocr_confidence(image)
            }
            
            return text.strip(), metadata
            
        except Exception as e:
            logger.error(f"Failed to process image file: {e}")
            return "", {}
    
    def get_ocr_confidence(self, image: Image.Image) -> float:
        """Get OCR confidence score"""
        try:
            # Get OCR data with confidence scores
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            # Calculate average confidence
            confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
            return sum(confidences) / len(confidences) / 100.0 if confidences else 0.0
            
        except Exception:
            return 0.0

class AudioProcessor:
    """Handles audio file processing using speech recognition"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
    
    async def process_audio(self, file_path: Path) -> Tuple[str, Dict]:
        """Process audio files using speech recognition"""
        try:
            # Load audio file
            audio = AudioSegment.from_file(str(file_path))
            
            # Convert to WAV if necessary
            if file_path.suffix.lower() != '.wav':
                wav_path = file_path.with_suffix('.wav')
                audio.export(str(wav_path), format="wav")
                audio_file = str(wav_path)
            else:
                audio_file = str(file_path)
            
            # Perform speech recognition
            with sr.AudioFile(audio_file) as source:
                audio_data = self.recognizer.record(source)
            
            # Try multiple recognition services
            text = await self.recognize_audio(audio_data)
            
            metadata = {
                "duration": len(audio) / 1000.0,  # Duration in seconds
                "sample_rate": audio.frame_rate,
                "channels": audio.channels
            }
            
            # Clean up temporary file
            if file_path.suffix.lower() != '.wav':
                os.remove(wav_path)
            
            return text, metadata
            
        except Exception as e:
            logger.error(f"Failed to process audio file: {e}")
            return "", {}
    
    async def recognize_audio(self, audio_data) -> str:
        """Recognize speech from audio data"""
        # Try Google Speech Recognition first
        try:
            text = self.recognizer.recognize_google(audio_data)
            return text
        except sr.UnknownValueError:
            logger.warning("Google Speech Recognition could not understand audio")
        except sr.RequestError as e:
            logger.warning(f"Google Speech Recognition error: {e}")
        
        # Try other recognition services as fallback
        # (In a full implementation, you would add more services)
        
        return ""

class VideoProcessor:
    """Handles video file processing"""
    
    async def process_video(self, file_path: Path) -> Tuple[str, Dict]:
        """Process video files (extract audio and text)"""
        try:
            # Load video
            video = VideoFileClip(str(file_path))
            
            # Extract audio
            audio_path = file_path.with_suffix('.wav')
            video.audio.write_audiofile(str(audio_path), verbose=False, logger=None)
            
            # Process audio
            audio_processor = AudioProcessor()
            text, audio_metadata = await audio_processor.process_audio(audio_path)
            
            # Clean up temporary audio file
            os.remove(audio_path)
            
            metadata = {
                "duration": video.duration,
                "fps": video.fps,
                "size": video.size,
                "audio_metadata": audio_metadata
            }
            
            video.close()
            
            return text, metadata
            
        except Exception as e:
            logger.error(f"Failed to process video file: {e}")
            return "", {}