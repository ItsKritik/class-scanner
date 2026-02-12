"""
Управление звуковыми уведомлениями
"""

import logging
from pathlib import Path

import pygame

from config import ALERT_SOUND

logger = logging.getLogger(__name__)


class AudioManager:
    """Менеджер звуковых уведомлений"""
    
    def __init__(self):
        """Инициализировать менеджер звука"""
        try:
            pygame.mixer.init()
            self.is_initialized = True
            logger.info("Менеджер звука инициализирован")
        except Exception as e:
            logger.error(f"Ошибка при инициализации звука: {e}")
            self.is_initialized = False
        
        self.alert_sound = None
        self._load_sounds()
    
    def _load_sounds(self):
        """Загрузить звуковые файлы"""
        if not self.is_initialized:
            return
        
        try:
            if ALERT_SOUND.exists():
                self.alert_sound = pygame.mixer.Sound(str(ALERT_SOUND))
                logger.info(f"Звук уведомления загружен: {ALERT_SOUND}")
            else:
                logger.warning(f"Файл звука не найден: {ALERT_SOUND}")
        except Exception as e:
            logger.error(f"Ошибка при загрузке звука: {e}")
    
    def play_alert(self):
        """Воспроизвести звук уведомления"""
        if not self.is_initialized or not self.alert_sound:
            return
        
        try:
            self.alert_sound.play()
            logger.debug("Звук уведомления воспроизведен")
        except Exception as e:
            logger.error(f"Ошибка при воспроизведении звука: {e}")
    
    def set_volume(self, volume: float):
        """
        Установить громкость (0.0 - 1.0)
        
        Args:
            volume: Громкость от 0.0 до 1.0
        """
        if not self.is_initialized:
            return
        
        try:
            volume = max(0.0, min(1.0, volume))
            pygame.mixer.music.set_volume(volume)
            logger.info(f"Громкость установлена: {volume}")
        except Exception as e:
            logger.error(f"Ошибка при установке громкости: {e}")
