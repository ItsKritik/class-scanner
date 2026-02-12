"""
Обработка ошибок и исключений
"""

import logging
import traceback
from typing import Callable, Any, Optional
from functools import wraps

logger = logging.getLogger(__name__)


class ApplicationError(Exception):
    """Базовый класс для ошибок приложения"""
    
    def __init__(self, message: str, error_code: int = 1):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class CameraError(ApplicationError):
    """Ошибка камеры"""
    
    def __init__(self, message: str):
        super().__init__(f"Ошибка камеры: {message}", 101)


class DatabaseError(ApplicationError):
    """Ошибка БД"""
    
    def __init__(self, message: str):
        super().__init__(f"Ошибка БД: {message}", 102)


class VisionError(ApplicationError):
    """Ошибка компьютерного зрения"""
    
    def __init__(self, message: str):
        super().__init__(f"Ошибка компьютерного зрения: {message}", 103)


class ConfigError(ApplicationError):
    """Ошибка конфигурации"""
    
    def __init__(self, message: str):
        super().__init__(f"Ошибка конфигурации: {message}", 104)


def handle_errors(default_return: Any = None, log_traceback: bool = True):
    """
    Декоратор для обработки ошибок
    
    Args:
        default_return: Значение по умолчанию при ошибке
        log_traceback: Логировать ли полный traceback
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except ApplicationError as e:
                logger.error(f"{e.message} (код: {e.error_code})")
                return default_return
            except Exception as e:
                error_msg = f"Ошибка в {func.__name__}: {str(e)}"
                logger.error(error_msg)
                
                if log_traceback:
                    logger.error(traceback.format_exc())
                
                return default_return
        
        return wrapper
    
    return decorator


class ErrorLogger:
    """Логгер ошибок с сохранением в файл"""
    
    def __init__(self, log_file: str = "errors.log"):
        self.log_file = log_file
    
    def log_error(self, error: Exception, context: str = ""):
        """Логировать ошибку"""
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(f"\n{'='*60}\n")
                f.write(f"Время: {self._get_timestamp()}\n")
                f.write(f"Контекст: {context}\n")
                f.write(f"Ошибка: {str(error)}\n")
                f.write(f"Тип: {type(error).__name__}\n")
                f.write(f"Traceback:\n{traceback.format_exc()}\n")
        except Exception as e:
            logger.error(f"Ошибка при логировании ошибки: {e}")
    
    @staticmethod
    def _get_timestamp() -> str:
        """Получить текущее время"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class RetryHandler:
    """Обработчик повторных попыток"""
    
    def __init__(self, max_retries: int = 3, delay: float = 1.0):
        """
        Инициализировать обработчик повторных попыток
        
        Args:
            max_retries: Максимальное количество повторов
            delay: Задержка между повторами в секундах
        """
        self.max_retries = max_retries
        self.delay = delay
    
    def retry(self, func: Callable, *args, **kwargs) -> Any:
        """
        Выполнить функцию с повторными попытками
        
        Args:
            func: Функция для выполнения
            *args: Позиционные аргументы
            **kwargs: Именованные аргументы
            
        Returns:
            Результат функции
        """
        import time
        
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_error = e
                logger.warning(
                    f"Попытка {attempt + 1}/{self.max_retries} не удалась: {str(e)}"
                )
                
                if attempt < self.max_retries - 1:
                    time.sleep(self.delay)
        
        logger.error(f"Все {self.max_retries} попыток не удались")
        raise last_error


def safe_execute(func: Callable, *args, default: Any = None, **kwargs) -> Any:
    """
    Безопасно выполнить функцию
    
    Args:
        func: Функция для выполнения
        *args: Позиционные аргументы
        default: Значение по умолчанию при ошибке
        **kwargs: Именованные аргументы
        
    Returns:
        Результат функции или значение по умолчанию
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger.error(f"Ошибка при выполнении {func.__name__}: {str(e)}")
        return default
