"""
Logging Configuration for Human-Signal AI
Sets up comprehensive logging for the system
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional
import os

def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    console_output: bool = True,
    max_bytes: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5
):
    """
    Setup comprehensive logging for Human-Signal AI
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (optional)
        console_output: Whether to output to console
        max_bytes: Maximum size of log file before rotation
        backup_count: Number of backup log files to keep
    """
    
    # Create logs directory if it doesn't exist
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s - %(message)s'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    console_formatter = logging.Formatter(
        '%(levelname)s - %(name)s - %(message)s'
    )
    
    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level.upper()))
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        try:
            # Use rotating file handler for automatic log rotation
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding='utf-8'
            )
            file_handler.setLevel(getattr(logging, log_level.upper()))
            file_handler.setFormatter(detailed_formatter)
            root_logger.addHandler(file_handler)
            
            print(f"Logging to file: {log_file}")
            
        except Exception as e:
            print(f"Warning: Could not setup file logging: {e}")
            # Fallback to basic file handler
            try:
                file_handler = logging.FileHandler(log_file, encoding='utf-8')
                file_handler.setLevel(getattr(logging, log_level.upper()))
                file_handler.setFormatter(detailed_formatter)
                root_logger.addHandler(file_handler)
            except Exception as e2:
                print(f"Error: Failed to setup file logging: {e2}")
    
    # Set specific logger levels for noisy libraries
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)
    logging.getLogger('matplotlib').setLevel(logging.WARNING)
    logging.getLogger('PIL').setLevel(logging.WARNING)
    
    # Log the setup
    logger = logging.getLogger(__name__)
    logger.info(f"Logging setup complete - Level: {log_level.upper()}")
    if log_file:
        logger.info(f"Log file: {log_file}")
    if console_output:
        logger.info("Console output enabled")

def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a specific module
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)

def set_log_level(level: str):
    """
    Change the logging level at runtime
    
    Args:
        level: New logging level
    """
    try:
        new_level = getattr(logging, level.upper())
        root_logger = logging.getLogger()
        root_logger.setLevel(new_level)
        
        # Update all handlers
        for handler in root_logger.handlers:
            handler.setLevel(new_level)
        
        logger = logging.getLogger(__name__)
        logger.info(f"Log level changed to {level.upper()}")
        
    except AttributeError:
        print(f"Invalid log level: {level}")
        print("Valid levels: DEBUG, INFO, WARNING, ERROR, CRITICAL")

def add_file_handler(
    log_file: str,
    level: str = "INFO",
    formatter: Optional[logging.Formatter] = None
):
    """
    Add an additional file handler to the root logger
    
    Args:
        log_file: Path to log file
        level: Logging level for this handler
        formatter: Custom formatter (optional)
    """
    try:
        # Create directory if it doesn't exist
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create handler
        handler = logging.FileHandler(log_file, encoding='utf-8')
        handler.setLevel(getattr(logging, level.upper()))
        
        # Use custom formatter or default
        if formatter:
            handler.setFormatter(formatter)
        else:
            handler.setFormatter(logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            ))
        
        # Add to root logger
        root_logger = logging.getLogger()
        root_logger.addHandler(handler)
        
        logger = logging.getLogger(__name__)
        logger.info(f"Added file handler: {log_file} (level: {level.upper()})")
        
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to add file handler: {e}")

def setup_performance_logging(
    log_file: str = "logs/performance.log",
    level: str = "INFO"
):
    """
    Setup specialized logging for performance metrics
    
    Args:
        log_file: Path to performance log file
        level: Logging level for performance logs
    """
    try:
        # Create performance logger
        perf_logger = logging.getLogger("performance")
        perf_logger.setLevel(getattr(logging, level.upper()))
        
        # Create file handler
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        handler = logging.FileHandler(log_file, encoding='utf-8')
        handler.setLevel(getattr(logging, level.upper()))
        
        # Performance-specific formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        
        perf_logger.addHandler(handler)
        
        # Prevent propagation to root logger
        perf_logger.propagate = False
        
        logger = logging.getLogger(__name__)
        logger.info(f"Performance logging setup: {log_file}")
        
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to setup performance logging: {e}")

def setup_error_logging(
    log_file: str = "logs/errors.log",
    level: str = "ERROR"
):
    """
    Setup specialized logging for errors
    
    Args:
        log_file: Path to error log file
        level: Logging level for error logs
    """
    try:
        # Create error logger
        error_logger = logging.getLogger("errors")
        error_logger.setLevel(getattr(logging, level.upper()))
        
        # Create file handler
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        handler = logging.FileHandler(log_file, encoding='utf-8')
        handler.setLevel(getattr(logging, level.upper()))
        
        # Error-specific formatter with stack traces
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s - %(message)s'
        )
        handler.setFormatter(formatter)
        
        error_logger.addHandler(handler)
        
        # Prevent propagation to root logger
        error_logger.propagate = False
        
        logger = logging.getLogger(__name__)
        logger.info(f"Error logging setup: {log_file}")
        
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to setup error logging: {e}")

# Convenience function for quick setup
def quick_setup():
    """Quick setup with default configuration"""
    setup_logging(
        log_level="INFO",
        log_file="logs/human_signal_ai.log",
        console_output=True
    )
    
    # Setup additional loggers
    setup_performance_logging()
    setup_error_logging()
    
    logger = logging.getLogger(__name__)
    logger.info("Quick logging setup complete")

if __name__ == "__main__":
    # Test logging setup
    quick_setup()
    
    logger = logging.getLogger(__name__)
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    
    # Test performance logging
    perf_logger = logging.getLogger("performance")
    perf_logger.info("Performance metric: 150ms response time")
    
    # Test error logging
    error_logger = logging.getLogger("errors")
    error_logger.error("This is an error that should go to error log")
