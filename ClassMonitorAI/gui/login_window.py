"""
Окно входа в приложение
"""

import logging
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QMessageBox, QStackedWidget
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

from database import DatabaseManager

logger = logging.getLogger(__name__)


class LoginWindow(QMainWindow):
    """Окно входа и регистрации"""
    
    login_successful = pyqtSignal(int)  # Сигнал с ID пользователя
    
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.init_ui()
        
    def init_ui(self):
        """Инициализировать интерфейс"""
        self.setWindowTitle("ClassMonitor AI - Вход")
        self.setGeometry(100, 100, 400, 350)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(30, 30, 30, 30)
        
        # Заголовок
        title = QLabel("ClassMonitor AI")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)
        
        subtitle = QLabel("Система мониторинга активности учащихся")
        subtitle.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(subtitle)
        
        main_layout.addSpacing(20)
        
        # Stacked widget для переключения между входом и регистрацией
        self.stacked_widget = QStackedWidget()
        
        # Страница входа
        login_page = self._create_login_page()
        self.stacked_widget.addWidget(login_page)
        
        # Страница регистрации
        register_page = self._create_register_page()
        self.stacked_widget.addWidget(register_page)
        
        main_layout.addWidget(self.stacked_widget)
        
        central_widget.setLayout(main_layout)
        
    def _create_login_page(self):
        """Создать страницу входа"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Логин
        login_label = QLabel("Логин:")
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите ваш логин")
        layout.addWidget(login_label)
        layout.addWidget(self.login_input)
        
        # Пароль
        password_label = QLabel("Пароль:")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Введите пароль")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(password_label)
        layout.addWidget(self.password_input)
        
        # Запомнить меня
        self.remember_checkbox = QCheckBox("Запомнить меня")
        layout.addWidget(self.remember_checkbox)
        
        layout.addSpacing(10)
        
        # Кнопки
        button_layout = QHBoxLayout()
        
        login_btn = QPushButton("Войти")
        login_btn.clicked.connect(self._handle_login)
        button_layout.addWidget(login_btn)
        
        register_btn = QPushButton("Создать аккаунт")
        register_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        button_layout.addWidget(register_btn)
        
        layout.addLayout(button_layout)
        layout.addStretch()
        
        page.setLayout(layout)
        return page
    
    def _create_register_page(self):
        """Создать страницу регистрации"""
        page = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Логин
        login_label = QLabel("Логин:")
        self.reg_login_input = QLineEdit()
        self.reg_login_input.setPlaceholderText("Придумайте логин")
        layout.addWidget(login_label)
        layout.addWidget(self.reg_login_input)
        
        # Пароль
        password_label = QLabel("Пароль:")
        self.reg_password_input = QLineEdit()
        self.reg_password_input.setPlaceholderText("Минимум 6 символов")
        self.reg_password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(password_label)
        layout.addWidget(self.reg_password_input)
        
        # Подтверждение пароля
        confirm_label = QLabel("Подтвердите пароль:")
        self.reg_confirm_input = QLineEdit()
        self.reg_confirm_input.setPlaceholderText("Повторите пароль")
        self.reg_confirm_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(confirm_label)
        layout.addWidget(self.reg_confirm_input)
        
        layout.addSpacing(10)
        
        # Кнопки
        button_layout = QHBoxLayout()
        
        register_btn = QPushButton("Зарегистрироваться")
        register_btn.clicked.connect(self._handle_register)
        button_layout.addWidget(register_btn)
        
        back_btn = QPushButton("Назад")
        back_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        button_layout.addWidget(back_btn)
        
        layout.addLayout(button_layout)
        layout.addStretch()
        
        page.setLayout(layout)
        return page
    
    def _handle_login(self):
        """Обработать вход"""
        username = self.login_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return
        
        if self.db.verify_password(username, password):
            user = self.db.get_user_by_username(username)
            if user:
                logger.info(f"Пользователь {username} успешно вошел")
                self.login_successful.emit(user.id)
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось загрузить данные пользователя")
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
            self.password_input.clear()
    
    def _handle_register(self):
        """Обработать регистрацию"""
        username = self.reg_login_input.text().strip()
        password = self.reg_password_input.text()
        confirm = self.reg_confirm_input.text()
        
        if not username or not password or not confirm:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return
        
        if len(password) < 6:
            QMessageBox.warning(self, "Ошибка", "Пароль должен быть минимум 6 символов")
            return
        
        if password != confirm:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают")
            return
        
        user = self.db.create_user(username, password)
        if user:
            QMessageBox.information(self, "Успех", "Аккаунт создан! Теперь войдите в систему")
            self.stacked_widget.setCurrentIndex(0)
            self.login_input.setText(username)
            self.reg_login_input.clear()
            self.reg_password_input.clear()
            self.reg_confirm_input.clear()
        else:
            QMessageBox.warning(self, "Ошибка", "Пользователь с таким логином уже существует")
