"""
Модуль утилит
"""

from .camera import Camera
from .notifications import NotificationManager
from .audio import AudioManager
from .logger import setup_logger
from .performance import (
    PerformanceMonitor,
    FrameSkipper,
    CacheManager,
    ThreadPool,
    MemoryOptimizer,
)
from .error_handler import (
    ApplicationError,
    CameraError,
    DatabaseError,
    VisionError,
    ConfigError,
    handle_errors,
    ErrorLogger,
    RetryHandler,
    safe_execute,
)

__all__ = [
    "Camera",
    "NotificationManager",
    "AudioManager",
    "setup_logger",
    "PerformanceMonitor",
    "FrameSkipper",
    "CacheManager",
    "ThreadPool",
    "MemoryOptimizer",
    "ApplicationError",
    "CameraError",
    "DatabaseError",
    "VisionError",
    "ConfigError",
    "handle_errors",
    "ErrorLogger",
    "RetryHandler",
    "safe_execute",
]
