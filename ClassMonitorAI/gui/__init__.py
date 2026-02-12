"""
Модуль графического интерфейса
"""

from .login_window import LoginWindow
from .main_window import MainWindow
from .monitoring_window import MonitoringWindow
from .stats_window import StatsWindow
from .settings_window import SettingsWindow
from .calibration_window import CalibrationWindow

__all__ = [
    "LoginWindow",
    "MainWindow",
    "MonitoringWindow",
    "StatsWindow",
    "SettingsWindow",
    "CalibrationWindow",
]
