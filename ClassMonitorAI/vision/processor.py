"""
Процессор видео - интеграция всех компонентов компьютерного зрения
"""

import logging
from typing import Dict, List, Tuple
import numpy as np

from config import VIDEO_FRAME_SKIP, MAX_PEOPLE
from .detector import Detector, Detection
from .pose_analyzer import PoseAnalyzer, Pose
from .behavior_classifier import BehaviorClassifier, BehaviorState
from .tracker import Tracker

logger = logging.getLogger(__name__)


class ProcessingResult:
    """Результат обработки одного кадра"""
    
    def __init__(self):
        self.tracked_persons: Dict[int, Detection] = {}
        self.poses: Dict[int, Pose] = {}
        self.behaviors: Dict[int, str] = {}
        self.frame_number = 0
        self.processing_time = 0.0


class VideoProcessor:
    """Процессор видео для анализа активности учащихся"""
    
    def __init__(self):
        """Инициализировать процессор видео"""
        logger.info("Инициализация процессора видео")
        
        self.detector = Detector()
        self.pose_analyzer = PoseAnalyzer()
        self.behavior_classifier = BehaviorClassifier()
        self.tracker = Tracker()
        
        self.frame_count = 0
        self.skip_counter = 0
        
        logger.info("Процессор видео инициализирован")
    
    def process_frame(self, frame: np.ndarray) -> ProcessingResult:
        """
        Обработать один кадр видео
        
        Args:
            frame: Кадр видео (numpy array, BGR)
            
        Returns:
            Результат обработки (ProcessingResult)
        """
        import time
        start_time = time.time()
        
        result = ProcessingResult()
        result.frame_number = self.frame_count
        
        # Пропустить кадры для оптимизации
        self.skip_counter += 1
        if self.skip_counter < VIDEO_FRAME_SKIP:
            return result
        
        self.skip_counter = 0
        self.frame_count += 1
        
        try:
            # Шаг 1: Детекция людей
            detections = self.detector.detect(frame)
            
            if len(detections) == 0:
                logger.debug("Люди не обнаружены")
                result.processing_time = time.time() - start_time
                return result
            
            # Ограничить количество людей
            if len(detections) > MAX_PEOPLE:
                detections = detections[:MAX_PEOPLE]
            
            logger.debug(f"Обнаружено {len(detections)} людей")
            
            # Шаг 2: Трекинг людей
            tracked = self.tracker.track(detections)
            result.tracked_persons = tracked
            
            # Шаг 3: Анализ поз для каждого отслеживаемого человека
            for person_id, detection in tracked.items():
                # Извлечь область вокруг человека
                x1, y1, x2, y2 = int(detection.x1), int(detection.y1), int(detection.x2), int(detection.y2)
                
                # Убедиться, что координаты в пределах кадра
                x1 = max(0, x1)
                y1 = max(0, y1)
                x2 = min(frame.shape[1], x2)
                y2 = min(frame.shape[0], y2)
                
                person_frame = frame[y1:y2, x1:x2]
                
                if person_frame.size == 0:
                    continue
                
                # Анализировать позу
                poses = self.pose_analyzer.analyze(person_frame)
                
                if poses:
                    pose = poses[0]
                    result.poses[person_id] = pose
                    
                    # Шаг 4: Классификация поведения
                    behavior = self.behavior_classifier.classify(person_id, pose)
                    result.behaviors[person_id] = behavior
            
            result.processing_time = time.time() - start_time
            
            logger.debug(f"Обработано {len(result.behaviors)} людей, время: {result.processing_time:.3f}s")
            
            return result
            
        except Exception as e:
            logger.error(f"Ошибка при обработке кадра: {e}")
            result.processing_time = time.time() - start_time
            return result
    
    def process_frames(self, frames: List[np.ndarray]) -> List[ProcessingResult]:
        """
        Обработать несколько кадров видео
        
        Args:
            frames: Список кадров видео
            
        Returns:
            Список результатов обработки
        """
        results = []
        for frame in frames:
            result = self.process_frame(frame)
            results.append(result)
        return results
    
    def reset(self):
        """Сбросить процессор"""
        self.tracker.reset()
        self.behavior_classifier = BehaviorClassifier()
        self.frame_count = 0
        self.skip_counter = 0
        logger.info("Процессор видео сброшен")
    
    def close(self):
        """Закрыть процессор"""
        self.pose_analyzer.close()
        logger.info("Процессор видео закрыт")
