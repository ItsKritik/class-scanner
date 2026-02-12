"""
Настройка логирования
"""

import logging
from pathlib import Path

from config import LOG_FILE, LOG_LEVEL, LOG_FORMAT


def setup_logger(name: str = None) -> logging.Logger:
    """
    Настроить логгер
    
    Args:
        name: Имя логгера
        
    Returns:
        Настроенный логгер
    """
    logger = logging.getLogger(name)
    
    # Проверить, не настроен ли уже
    if logger.handlers:
        return logger
    
    logger.setLevel(getattr(logging, LOG_LEVEL))
    
    # Форматер
    formatter = logging.Formatter(LOG_FORMAT)
    
    # Обработчик файла
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(LOG_FILE)
        file_handler.setLevel(getattr(logging, LOG_LEVEL))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Ошибка при создании файлового обработчика: {e}")
    
    # Обработчик консоли
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, LOG_LEVEL))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger
