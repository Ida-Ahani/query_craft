from typing import Dict, Any, Optional, Callable
from datetime import datetime
from functools import wraps
import json
import logging
import sys


_logger = logging.getLogger("query_craft.console")
if not _logger.handlers:
    _logger.setLevel(logging.INFO)
    stream_handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    stream_handler.setFormatter(formatter)
    _logger.addHandler(stream_handler)
    _logger.propagate = False


def _format_message(message: str, extra: Optional[Dict[str, Any]]) -> str:
    if not extra:
        return message
    try:
        serialized = json.dumps(extra, default=str, ensure_ascii=False)
    except Exception:
        serialized = str(extra)
    return f"{message} | extra={serialized}"


def log_info(message: str, extra: Optional[Dict[str, Any]] = None):
    """Log an info message to console"""
    _logger.info(_format_message(message, extra))


def log_warning(message: str, extra: Optional[Dict[str, Any]] = None):
    """Log a warning message to console"""
    _logger.warning(_format_message(message, extra))


def log_error(message: str, extra: Optional[Dict[str, Any]] = None):
    """Log an error message to console"""
    _logger.error(_format_message(message, extra))


def log_debug(message: str, extra: Optional[Dict[str, Any]] = None):
    """Log a debug message to console"""
    _logger.debug(_format_message(message, extra))
