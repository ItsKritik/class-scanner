"""
Модуль компьютерного зрения
"""

from .detector import Detector, Detection
from .pose_analyzer import PoseAnalyzer, Pose, Keypoint
from .behavior_classifier import BehaviorClassifier, BehaviorState, PersonBehavior
from .tracker import Tracker, TrackedPerson
from .processor import VideoProcessor, ProcessingResult

__all__ = [
    "Detector",
    "Detection",
    "PoseAnalyzer",
    "Pose",
    "Keypoint",
    "BehaviorClassifier",
    "BehaviorState",
    "PersonBehavior",
    "Tracker",
    "TrackedPerson",
    "VideoProcessor",
    "ProcessingResult",
]
