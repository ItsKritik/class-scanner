"""
Анализ поз с использованием MediaPipe
"""

import logging
import numpy as np
from typing import Dict, List, Tuple, Optional

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    mp = None

from config import POSE_CONFIDENCE, POSE_TRACKING_CONFIDENCE

logger = logging.getLogger(__name__)


class Keypoint:
    """Класс для хранения информации о ключевой точке"""
    
    def __init__(self, x: float, y: float, z: float, visibility: float):
        """
        Инициализировать ключевую точку
        
        Args:
            x, y, z: Координаты точки
            visibility: Видимость точки (0-1)
        """
        self.x = x
        self.y = y
        self.z = z
        self.visibility = visibility
    
    def to_dict(self):
        """Преобразовать в словарь"""
        return {
            "x": self.x,
            "y": self.y,
            "z": self.z,
            "visibility": self.visibility,
        }


class Pose:
    """Класс для хранения информации о позе человека"""
    
    # Индексы ключевых точек MediaPipe
    NOSE = 0
    LEFT_EYE = 2
    RIGHT_EYE = 5
    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_ELBOW = 13
    RIGHT_ELBOW = 14
    LEFT_WRIST = 15
    RIGHT_WRIST = 16
    LEFT_HIP = 23
    RIGHT_HIP = 24
    LEFT_KNEE = 25
    RIGHT_KNEE = 26
    LEFT_ANKLE = 27
    RIGHT_ANKLE = 28
    
    def __init__(self, keypoints: List[Keypoint]):
        """
        Инициализировать позу
        
        Args:
            keypoints: Список из 33 ключевых точек
        """
        self.keypoints = keypoints
    
    def get_keypoint(self, index: int) -> Optional[Keypoint]:
        """Получить ключевую точку по индексу"""
        if 0 <= index < len(self.keypoints):
            return self.keypoints[index]
        return None
    
    def is_visible(self, index: int, threshold: float = 0.5) -> bool:
        """Проверить видимость ключевой точки"""
        kp = self.get_keypoint(index)
        if kp is None:
            return False
        return kp.visibility >= threshold
    
    def get_distance(self, index1: int, index2: int) -> float:
        """Получить расстояние между двумя ключевыми точками"""
        kp1 = self.get_keypoint(index1)
        kp2 = self.get_keypoint(index2)
        
        if kp1 is None or kp2 is None:
            return 0.0
        
        dx = kp2.x - kp1.x
        dy = kp2.y - kp1.y
        dz = kp2.z - kp1.z
        
        return np.sqrt(dx**2 + dy**2 + dz**2)
    
    def to_dict(self):
        """Преобразовать в словарь"""
        return {
            "keypoints": [kp.to_dict() for kp in self.keypoints]
        }


class PoseAnalyzer:
    """Анализатор поз на основе MediaPipe"""
    
    def __init__(self):
        """Инициализировать анализатор поз"""
        logger.info("Инициализация анализатора поз MediaPipe")
        try:
            if not MEDIAPIPE_AVAILABLE:
                logger.error("MediaPipe не установлен")
                self.pose = None
                return
            
            self.mp_pose = mp.solutions.pose
            self.pose = self.mp_pose.Pose(
                static_image_mode=False,
                model_complexity=1,
                smooth_landmarks=True,
                min_detection_confidence=POSE_CONFIDENCE,
                min_tracking_confidence=POSE_TRACKING_CONFIDENCE
            )
            logger.info("Анализатор поз инициализирован успешно")
        except Exception as e:
            logger.error(f"Ошибка при инициализации анализатора поз: {e}")
            self.pose = None
    
    def analyze(self, frame: np.ndarray) -> List[Pose]:
        """
        Анализировать позы на кадре
        
        Args:
            frame: Кадр видео (numpy array, BGR)
            
        Returns:
            Список поз (Pose объекты)
        """
        if self.pose is None:
            logger.warning("Анализатор поз не инициализирован")
            return []
        
        try:
            # Преобразовать BGR в RGB
            frame_rgb = np.ascontiguousarray(frame[:, :, ::-1])
            
            # Запустить анализ
            results = self.pose.process(frame_rgb)
            
            poses = []
            
            # Обработать результаты
            if results.pose_landmarks:
                keypoints = []
                for landmark in results.pose_landmarks.landmark:
                    kp = Keypoint(
                        x=landmark.x,
                        y=landmark.y,
                        z=landmark.z,
                        visibility=landmark.visibility
                    )
                    keypoints.append(kp)
                
                pose = Pose(keypoints)
                poses.append(pose)
            
            logger.debug(f"Проанализировано {len(poses)} поз")
            return poses
            
        except Exception as e:
            logger.error(f"Ошибка при анализе поз: {e}")
            return []
    
    def analyze_batch(self, frames: List[np.ndarray]) -> List[List[Pose]]:
        """
        Анализировать позы на нескольких кадрах
        
        Args:
            frames: Список кадров видео
            
        Returns:
            Список списков поз для каждого кадра
        """
        results = []
        for frame in frames:
            results.append(self.analyze(frame))
        return results
    
    def close(self):
        """Закрыть анализатор поз"""
        if self.pose:
            self.pose.close()
            logger.info("Анализатор поз закрыт")
