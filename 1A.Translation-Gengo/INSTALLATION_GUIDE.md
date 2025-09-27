# 1A.Translation-Gengo Installation Guide

## Prerequisites

### System Requirements
- **OS**: Linux (Ubuntu 20.04+), Windows 10+, or macOS 10.15+
- **RAM**: Minimum 8GB (16GB recommended)
- **Storage**: 10GB free space
- **Internet**: Stable connection for API calls

### Required Software
1. **Python 3.8+** (Already installed ✓)
2. **Node.js 16+** (Already installed ✓)
3. **Git** (Already installed ✓)
4. **Chrome/Chromium Browser** (Already installed ✓)
5. **Visual Studio Code** (Already installed ✓)
6. **Cursor AI** (Already installed ✓)

## Step-by-Step Installation

### Step 1: Install Python Dependencies

```bash
# Navigate to the project directory
cd /workspace/1A.Translation-Gengo

# Install Python dependencies
pip3 install -r requirements.txt

# Install additional system dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-chi-sim \
    ffmpeg \
    libasound2-dev \
    portaudio19-dev \
    python3-pyaudio
```

### Step 2: Install Node.js Dependencies

```bash
# Install Node.js dependencies
npm install

# Install additional global packages if needed
npm install -g nodemon
```

### Step 3: Download NLTK Data

```bash
# Run Python script to download NLTK data
python3 -c "
import nltk
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('wordnet')
nltk.download('averaged_perceptron_tagger')
nltk.download('maxent_ne_chunker')
nltk.download('words')
nltk.download('vader_lexicon')
print('NLTK data downloaded successfully')
"
```

### Step 4: Download spaCy Models

```bash
# Install spaCy models for different languages
python3 -m spacy download en_core_web_sm
python3 -m spacy download zh_core_web_sm

# For other languages (optional)
# python3 -m spacy download ja_core_news_sm
# python3 -m spacy download ko_core_news_sm
# python3 -m spacy download es_core_news_sm
# python3 -m spacy download fr_core_news_sm
# python3 -m spacy download de_core_news_sm
```

### Step 5: Configure API Keys

1. **Copy configuration template:**
```bash
cp Config/config_template.json Config/config.json
```

2. **Edit configuration file:**
```bash
nano Config/config.json
```

3. **Update the following API keys:**
   - **DeepL API Key**: Get from [DeepL API](https://www.deepl.com/pro-api)
   - **OpenAI API Key**: Get from [OpenAI Platform](https://platform.openai.com/api-keys)
   - **Anthropic API Key**: Get from [Anthropic Console](https://console.anthropic.com/)

4. **Update Gengo credentials:**
   - Replace `YOUR_GENGO_USERNAME` with your Gengo username
   - Replace `YOUR_GENGO_PASSWORD` with your Gengo password

### Step 6: Run Setup Script

```bash
# Make setup script executable
chmod +x Scripts/setup.py

# Run setup script
python3 Scripts/setup.py
```

### Step 7: Test Installation

```bash
# Test the system
python3 Scripts/test_installation.py
```

## Configuration Options

### Translation Settings

```json
{
  "translation": {
    "source_language": "en",
    "target_language": "zh-CN",
    "quality_threshold": 0.98,
    "max_processing_time_minutes": 30,
    "idiom_translation": true,
    "context_aware": true,
    "preserve_formatting": true
  }
}
```

### Human Behavior Settings

```json
{
  "gengo": {
    "human_behavior": {
      "typing_speed_min": 50,
      "typing_speed_max": 120,
      "pause_between_actions_min": 0.5,
      "pause_between_actions_max": 2.0,
      "mouse_movement_variance": 0.1,
      "scroll_behavior": true
    }
  }
}
```

## Usage

### Basic Usage

1. **Place files in Input directory:**
```bash
cp your_file.txt Input/
```

2. **Run translation:**
```bash
python3 start_translation.py
```

3. **Check results in Output directory:**
```bash
ls -la Output/
```

### Advanced Usage

```bash
# Run with specific configuration
python3 Scripts/main.py --config Config/custom_config.json

# Run in background
nohup python3 start_translation.py > logs/translation.log 2>&1 &

# Monitor progress
tail -f Logs/translation.log
```

## Troubleshooting

### Common Issues

1. **ChromeDriver Issues:**
```bash
# Update ChromeDriver
pip3 install --upgrade webdriver-manager
```

2. **Permission Issues:**
```bash
# Fix permissions
chmod +x Scripts/*.py
chmod +x start_translation.py
```

3. **API Key Issues:**
   - Verify API keys are correct
   - Check API quotas and limits
   - Ensure internet connection is stable

4. **Memory Issues:**
   - Reduce `max_concurrent_tasks` in config
   - Process smaller files
   - Close other applications

### Log Files

- **Main log**: `Logs/translation.log`
- **Setup log**: `Logs/setup.log`
- **Error log**: `Logs/error.log`

### Performance Optimization

1. **For better performance:**
   - Use SSD storage
   - Increase RAM to 16GB+
   - Use faster internet connection
   - Close unnecessary applications

2. **For accuracy:**
   - Use DeepL Pro API (higher limits)
   - Enable all quality control features
   - Use context-aware translation
   - Maintain updated glossaries

## Security Notes

1. **API Keys**: Never commit API keys to version control
2. **Passwords**: Use environment variables for sensitive data
3. **Network**: Use VPN if required by your organization
4. **Updates**: Regularly update dependencies for security patches

## Support

For issues and questions:
1. Check the logs in `Logs/` directory
2. Review this installation guide
3. Check the main README.md file
4. Verify all prerequisites are installed correctly

## Next Steps

After successful installation:
1. Test with sample files
2. Configure your preferred settings
3. Set up automated scheduling (optional)
4. Monitor performance and adjust settings as needed