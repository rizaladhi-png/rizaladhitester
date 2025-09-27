# Claude AI Prompts for 1A.Translation-Gengo

## Overview
This document contains prompts to be used with Claude AI (via Cursor) to generate additional code and scripts for the 1A.Translation-Gengo translation automation system.

## Context Synchronization
Always maintain context about the 1A.Translation-Gengo system when using these prompts. The system is a comprehensive translation automation platform with the following key characteristics:

- **Target**: English to Simplified Chinese translation
- **Platform**: Gengo.com integration
- **Accuracy Goal**: >98%
- **Processing Time**: <30 minutes
- **Human-like Behavior**: Simulated typing, mouse movement, work patterns
- **AI Providers**: DeepL, OpenAI GPT-4, Anthropic Claude
- **File Support**: Text, documents, images, audio, video
- **Quality Control**: 8-point assessment system
- **Database**: SQLite with comprehensive tracking

## Prompt 1: Missing Import Fixes

```
Context: I'm working on the 1A.Translation-Gengo translation automation system. I need to fix missing imports in the human_behavior.py module.

Current Issue: The module uses Keys from selenium but doesn't import it properly.

Task: Fix the import statement in the human_behavior.py module to properly import Keys from selenium.webdriver.common.keys. The module is located at Scripts/modules/human_behavior.py and contains methods like simulate_typing_error and simulate_backspace_correction that use Keys.BACKSPACE.

Requirements:
1. Add the proper import at the top of the file
2. Ensure all selenium-related imports are properly organized
3. Maintain the existing code structure and functionality
4. Follow Python best practices for import organization

Please provide the corrected import section for the file.
```

## Prompt 2: Error Handling Enhancement

```
Context: I'm working on the 1A.Translation-Gengo translation automation system. I need to enhance error handling across all modules.

Current System: The system has multiple modules (translation_engine.py, browser_automation.py, file_processor.py, quality_controller.py, human_behavior.py, database_manager.py) that need robust error handling.

Task: Create a comprehensive error handling system that includes:
1. Custom exception classes for different error types
2. Retry mechanisms with exponential backoff
3. Graceful degradation when services are unavailable
4. Detailed error logging with context
5. User-friendly error messages

Requirements:
1. Create a new file: Scripts/modules/error_handler.py
2. Define custom exception classes for:
   - TranslationError
   - BrowserAutomationError
   - FileProcessingError
   - QualityControlError
   - DatabaseError
   - APIError
3. Implement retry decorators with configurable attempts and delays
4. Add context-aware error logging
5. Provide fallback mechanisms for critical operations

Please generate the complete error_handler.py module.
```

## Prompt 3: Configuration Validation

```
Context: I'm working on the 1A.Translation-Gengo translation automation system. I need to add configuration validation to ensure all settings are correct before starting the system.

Current System: The system loads configuration from Config/config.json but doesn't validate the settings.

Task: Create a configuration validator that:
1. Validates all required fields are present
2. Checks API key formats and validity
3. Validates file paths and permissions
4. Ensures numeric values are within acceptable ranges
5. Validates language codes and supported formats
6. Checks database connectivity
7. Verifies browser automation prerequisites

Requirements:
1. Create a new file: Scripts/modules/config_validator.py
2. Implement a ConfigValidator class with methods for:
   - validate_api_keys()
   - validate_file_paths()
   - validate_numeric_settings()
   - validate_language_codes()
   - validate_database_config()
   - validate_browser_config()
3. Return detailed validation results with specific error messages
4. Provide suggestions for fixing validation issues
5. Support both strict and lenient validation modes

Please generate the complete config_validator.py module.
```

## Prompt 4: Performance Monitoring

```
Context: I'm working on the 1A.Translation-Gengo translation automation system. I need to add comprehensive performance monitoring to track system metrics.

Current System: The system processes translations but doesn't have detailed performance monitoring.

Task: Create a performance monitoring system that tracks:
1. Translation processing times
2. API response times and success rates
3. Memory and CPU usage
4. File processing statistics
5. Quality assessment metrics
6. Browser automation performance
7. Database operation times

Requirements:
1. Create a new file: Scripts/modules/performance_monitor.py
2. Implement a PerformanceMonitor class with methods for:
   - start_timer(context)
   - end_timer(context)
   - record_metric(name, value, tags)
   - get_performance_summary()
   - export_metrics(format='json')
3. Use decorators for automatic timing of functions
4. Store metrics in memory with configurable retention
5. Provide real-time performance dashboards
6. Generate performance reports
7. Alert on performance degradation

Please generate the complete performance_monitor.py module.
```

## Prompt 5: Batch Processing Enhancement

```
Context: I'm working on the 1A.Translation-Gengo translation automation system. I need to enhance batch processing capabilities for handling multiple files efficiently.

Current System: The system processes files one by one from the Input directory.

Task: Create an advanced batch processor that:
1. Processes multiple files concurrently with resource management
2. Handles different file types in optimized order
3. Provides progress tracking and resumption capabilities
4. Implements priority queuing for urgent files
5. Supports batch configuration and scheduling
6. Handles failures gracefully with retry mechanisms

Requirements:
1. Create a new file: Scripts/batch_processor.py
2. Implement a BatchProcessor class with methods for:
   - add_files(file_list, priority='normal')
   - process_batch(config)
   - pause_batch()
   - resume_batch()
   - get_batch_status()
   - export_batch_results()
3. Support different processing strategies:
   - Sequential processing
   - Parallel processing with limits
   - Priority-based processing
4. Include progress callbacks and status updates
5. Handle large file sets efficiently
6. Provide batch statistics and reporting

Please generate the complete batch_processor.py module.
```

## Prompt 6: API Rate Limiting

```
Context: I'm working on the 1A.Translation-Gengo translation automation system. I need to implement intelligent API rate limiting to avoid hitting service limits.

Current System: The system makes API calls to DeepL, OpenAI, and Anthropic but doesn't have sophisticated rate limiting.

Task: Create an API rate limiter that:
1. Tracks API usage across all providers
2. Implements token bucket algorithm for rate limiting
3. Handles different rate limits for different endpoints
4. Provides backoff strategies for rate limit hits
5. Monitors quota usage and provides warnings
6. Implements request queuing and prioritization

Requirements:
1. Create a new file: Scripts/modules/api_rate_limiter.py
2. Implement an APIRateLimiter class with methods for:
   - can_make_request(provider, endpoint)
   - make_request_with_limiting(provider, endpoint, request_func)
   - get_usage_stats(provider)
   - reset_limits(provider)
   - configure_limits(provider, limits)
3. Support multiple rate limiting strategies:
   - Token bucket
   - Sliding window
   - Fixed window
4. Provide real-time usage monitoring
5. Handle rate limit responses gracefully
6. Implement intelligent retry with jitter

Please generate the complete api_rate_limiter.py module.
```

## Prompt 7: Translation Memory System

```
Context: I'm working on the 1A.Translation-Gengo translation automation system. I need to implement a translation memory system to improve consistency and speed.

Current System: The system translates content but doesn't learn from previous translations.

Task: Create a translation memory system that:
1. Stores and retrieves previous translations
2. Finds similar content for reuse
3. Maintains translation consistency
4. Learns from user corrections
5. Provides fuzzy matching for similar content
6. Manages memory size and cleanup

Requirements:
1. Create a new file: Scripts/modules/translation_memory.py
2. Implement a TranslationMemory class with methods for:
   - add_translation(source, target, metadata)
   - find_similar_translations(source, threshold=0.8)
   - get_translation(source)
   - update_translation(source, new_target)
   - cleanup_old_entries(days=90)
   - export_memory(format='json')
3. Use vector similarity for finding similar content
4. Implement efficient storage and retrieval
5. Support different similarity algorithms
6. Provide memory statistics and analytics
7. Handle memory size limits gracefully

Please generate the complete translation_memory.py module.
```

## Prompt 8: Web Interface

```
Context: I'm working on the 1A.Translation-Gengo translation automation system. I need to create a web interface for monitoring and controlling the system.

Current System: The system runs via command line but needs a web interface for better user experience.

Task: Create a web interface using Flask that provides:
1. Dashboard with system status and metrics
2. File upload and management interface
3. Translation progress monitoring
4. Quality assessment results display
5. Configuration management interface
6. Log viewing and filtering
7. Performance analytics dashboard

Requirements:
1. Create a new directory: web_interface/
2. Create files:
   - app.py (main Flask application)
   - templates/ (HTML templates)
   - static/ (CSS, JavaScript, images)
   - routes/ (route handlers)
3. Implement features:
   - Real-time updates using WebSockets
   - File upload with progress bars
   - Interactive charts for metrics
   - Responsive design for mobile
   - User authentication and authorization
4. Integrate with existing system components
5. Provide RESTful API endpoints
6. Include comprehensive error handling

Please generate the complete web interface structure with key files.
```

## Prompt 9: Testing Framework

```
Context: I'm working on the 1A.Translation-Gengo translation automation system. I need to create a comprehensive testing framework to ensure system reliability.

Current System: The system has basic test files but needs a complete testing framework.

Task: Create a testing framework that includes:
1. Unit tests for all modules
2. Integration tests for component interactions
3. End-to-end tests for complete workflows
4. Performance tests for load and stress testing
5. Mock services for external API dependencies
6. Test data generation and management
7. Automated test execution and reporting

Requirements:
1. Create a new directory: tests/
2. Create test files for each module:
   - test_translation_engine.py
   - test_browser_automation.py
   - test_file_processor.py
   - test_quality_controller.py
   - test_human_behavior.py
   - test_database_manager.py
3. Implement test utilities:
   - Mock API responses
   - Test data generators
   - Performance benchmarks
   - Test fixtures and setup
4. Use pytest framework with plugins
5. Include test coverage reporting
6. Provide test execution scripts
7. Integrate with CI/CD pipeline

Please generate the complete testing framework structure with key test files.
```

## Prompt 10: Documentation Generator

```
Context: I'm working on the 1A.Translation-Gengo translation automation system. I need to create an automated documentation generator to keep documentation up-to-date.

Current System: The system has manual documentation that needs to be automatically generated and updated.

Task: Create a documentation generator that:
1. Extracts docstrings and comments from code
2. Generates API documentation
3. Creates user guides from code examples
4. Updates configuration documentation
5. Generates system architecture diagrams
6. Creates troubleshooting guides
7. Maintains version history and changelog

Requirements:
1. Create a new file: Scripts/generate_docs.py
2. Implement a DocumentationGenerator class with methods for:
   - extract_code_documentation()
   - generate_api_docs()
   - create_user_guides()
   - update_config_docs()
   - generate_diagrams()
   - create_troubleshooting_guide()
3. Use tools like Sphinx, MkDocs, or custom generators
4. Support multiple output formats (HTML, PDF, Markdown)
5. Include code examples and usage patterns
6. Provide automated updates on code changes
7. Generate interactive documentation

Please generate the complete documentation generator with key components.
```

## Usage Instructions

1. **Copy the relevant prompt** from this document
2. **Paste it into Claude AI** (via Cursor)
3. **Ensure context is maintained** about the 1A.Translation-Gengo system
4. **Review the generated code** for accuracy and integration
5. **Test the generated components** with the existing system
6. **Update documentation** as needed

## Context Maintenance

When using these prompts, always remind Claude AI about:
- The system's purpose: Gengo.com translation automation
- Target languages: English to Simplified Chinese
- Accuracy requirements: >98%
- Processing time limits: <30 minutes
- Human-like behavior simulation requirements
- Integration with existing modules and architecture
- Python 3.8+ compatibility requirements
- Error handling and logging standards

## Integration Notes

After generating code with these prompts:
1. **Test integration** with existing modules
2. **Update imports** and dependencies as needed
3. **Add to requirements.txt** if new packages are used
4. **Update configuration** files if new settings are added
5. **Run test suite** to ensure compatibility
6. **Update documentation** to reflect new features

This approach ensures that all generated code integrates seamlessly with the existing 1A.Translation-Gengo system while maintaining high quality and consistency.