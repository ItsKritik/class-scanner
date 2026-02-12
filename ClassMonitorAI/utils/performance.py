"""
Оптимизация производительности приложения
"""

import logging
import psutil
import threading
from typing import Callable, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """Монитор производительности приложения"""
    
    def __init__(self, check_interval: int = 5):
        """
        Инициализировать монитор производительности
        
        Args:
            check_interval: Интервал проверки в секундах
        """
        self.check_interval = check_interval
        self.is_running = False
        self.monitor_thread = None
        
        self.cpu_usage = 0.0
        self.memory_usage = 0.0
        self.memory_percent = 0.0
        
        logger.info("Монитор производительности инициализирован")
    
    def start(self):
        """Начать мониторинг"""
        if self.is_running:
            return
        
        self.is_running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("Мониторинг производительности начат")
    
    def stop(self):
        """Остановить мониторинг"""
        self.is_running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        logger.info("Мониторинг производительности остановлен")
    
    def _monitor_loop(self):
        """Основной цикл мониторинга"""
        while self.is_running:
            try:
                # Получить информацию о процессе
                process = psutil.Process()
                
                # CPU usage
                self.cpu_usage = process.cpu_percent(interval=1)
                
                # Memory usage
                memory_info = process.memory_info()
                self.memory_usage = memory_info.rss / (1024 * 1024)  # MB
                self.memory_percent = process.memory_percent()
                
                # Логирование если превышены пороги
                if self.cpu_usage > 80:
                    logger.warning(f"Высокое использование CPU: {self.cpu_usage:.1f}%")
                
                if self.memory_percent > 50:
                    logger.warning(f"Высокое использование памяти: {self.memory_percent:.1f}%")
                
            except Exception as e:
                logger.error(f"Ошибка при мониторинге производительности: {e}")
            
            # Ждать перед следующей проверкой
            for _ in range(self.check_interval):
                if not self.is_running:
                    break
                threading.Event().wait(1)
    
    def get_stats(self) -> dict:
        """Получить статистику производительности"""
        return {
            "cpu_usage": self.cpu_usage,
            "memory_usage_mb": self.memory_usage,
            "memory_percent": self.memory_percent,
            "timestamp": datetime.now().isoformat(),
        }


class FrameSkipper:
    """Оптимизация обработки видео через пропуск кадров"""
    
    def __init__(self, skip_count: int = 2):
        """
        Инициализировать пропускатель кадров
        
        Args:
            skip_count: Количество кадров для пропуска
        """
        self.skip_count = skip_count
        self.frame_counter = 0
    
    def should_process(self) -> bool:
        """Проверить, нужно ли обрабатывать текущий кадр"""
        self.frame_counter += 1
        
        if self.frame_counter >= self.skip_count:
            self.frame_counter = 0
            return True
        
        return False
    
    def reset(self):
        """Сбросить счетчик"""
        self.frame_counter = 0


class CacheManager:
    """Менеджер кэша для оптимизации"""
    
    def __init__(self, max_size: int = 100):
        """
        Инициализировать менеджер кэша
        
        Args:
            max_size: Максимальный размер кэша
        """
        self.cache = {}
        self.max_size = max_size
        self.hits = 0
        self.misses = 0
    
    def get(self, key: str) -> Optional[object]:
        """Получить значение из кэша"""
        if key in self.cache:
            self.hits += 1
            return self.cache[key]
        
        self.misses += 1
        return None
    
    def set(self, key: str, value: object):
        """Установить значение в кэш"""
        if len(self.cache) >= self.max_size:
            # Удалить первый элемент (FIFO)
            first_key = next(iter(self.cache))
            del self.cache[first_key]
        
        self.cache[key] = value
    
    def clear(self):
        """Очистить кэш"""
        self.cache.clear()
        self.hits = 0
        self.misses = 0
    
    def get_stats(self) -> dict:
        """Получить статистику кэша"""
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": hit_rate,
        }


class ThreadPool:
    """Простой пул потоков для параллельной обработки"""
    
    def __init__(self, num_threads: int = 4):
        """
        Инициализировать пул потоков
        
        Args:
            num_threads: Количество потоков
        """
        self.num_threads = num_threads
        self.threads = []
        self.task_queue = []
        self.is_running = False
    
    def start(self):
        """Запустить пул потоков"""
        if self.is_running:
            return
        
        self.is_running = True
        
        for i in range(self.num_threads):
            thread = threading.Thread(target=self._worker, daemon=True)
            thread.start()
            self.threads.append(thread)
        
        logger.info(f"Пул потоков запущен с {self.num_threads} потоками")
    
    def stop(self):
        """Остановить пул потоков"""
        self.is_running = False
        
        for thread in self.threads:
            thread.join(timeout=2)
        
        self.threads.clear()
        logger.info("Пул потоков остановлен")
    
    def submit(self, task: Callable):
        """Добавить задачу в очередь"""
        self.task_queue.append(task)
    
    def _worker(self):
        """Рабочий поток"""
        while self.is_running:
            if self.task_queue:
                task = self.task_queue.pop(0)
                try:
                    task()
                except Exception as e:
                    logger.error(f"Ошибка при выполнении задачи: {e}")
            else:
                threading.Event().wait(0.1)


class MemoryOptimizer:
    """Оптимизатор памяти"""
    
    @staticmethod
    def get_memory_info() -> dict:
        """Получить информацию об использовании памяти"""
        try:
            process = psutil.Process()
            memory_info = process.memory_info()
            
            return {
                "rss_mb": memory_info.rss / (1024 * 1024),
                "vms_mb": memory_info.vms / (1024 * 1024),
                "percent": process.memory_percent(),
            }
        except Exception as e:
            logger.error(f"Ошибка при получении информации о памяти: {e}")
            return {}
    
    @staticmethod
    def cleanup():
        """Очистить память"""
        import gc
        
        try:
            collected = gc.collect()
            logger.info(f"Очищено объектов: {collected}")
        except Exception as e:
            logger.error(f"Ошибка при очистке памяти: {e}")
