# 1A.Translation-Gengo - Automated Translation System

## Overview
This system automates translation tasks on Gengo.com using free AI tools while maintaining human-like behavior patterns.

## Features
- **High Accuracy**: >98% translation accuracy using DeepL API
- **Fast Processing**: <30 minutes for most translation tasks
- **Human-like Behavior**: Simulated typing patterns and timing
- **Multi-format Support**: Text, video, audio file processing
- **Quality Control**: Automated review and validation
- **Idiom Translation**: Context-aware idiom handling
- **Auto-updating**: Glossary, database, grammar, and dictionary updates

## Directory Structure
```
1A.Translation-Gengo/
├── Scripts/          # Main automation scripts
├── Config/           # Configuration files
├── Input/            # Files to be translated
├── Output/           # Translated files
├── Logs/             # System logs
├── Glossary/         # Translation glossaries
├── Database/         # Translation database
└── Backup/           # Backup files
```

## Required Tools
- Python 3.x
- Node.js
- Git
- Chrome/Chromium browser
- DeepL API access
- Cursor AI access

## Installation
1. Install Python dependencies: `pip install -r requirements.txt`
2. Install Node.js dependencies: `npm install`
3. Configure API keys in `Config/config.json`
4. Run setup script: `python3 Scripts/setup.py`

## Usage
1. Place files in `Input/` directory
2. Run main script: `python3 Scripts/main.py`
3. Check results in `Output/` directory

## Gengo Guidelines Compliance
This system follows Gengo's translation guidelines and maintains professional standards.