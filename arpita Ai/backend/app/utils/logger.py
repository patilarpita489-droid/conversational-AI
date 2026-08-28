"""
Structured logging module for Zeno AI Backend.
"""

import logging
import sys
from typing import Optional


def setup_logger(
    name: str = "zeno-ai",
    level: str = "INFO"
) -> logging.Logger:
    """
    Sets up a structured logger with formatting.
    """
    logger = logging.getLogger(name)
    
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(numeric_level)
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(numeric_level)
        
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-7s | [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False
        
    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Retrieves or creates a child logger under zeno-ai namespace.
    """
    if name:
        return logging.getLogger(f"zeno-ai.{name}")
    return logging.getLogger("zeno-ai")
