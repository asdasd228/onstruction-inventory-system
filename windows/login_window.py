from PyQt6.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox
from PyQt6.QtCore import Qt

from utils.db_utils import fetch_all
from utils.audit import add_audit_log
from windows.main_window import MainWindow


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Авторизация")
        self.setFixedSize(380, 230)

        title = QLabel("ИС инвентаризации")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1e3a8a;")

        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Логин")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        login_button = QPushButton("Войти")
        login_button.clicked.connect(self.login)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addWidget(self.login_input)
        layout.addWidget(self.password_input)
        layout.addWidget(login_button)

        self.setLayout(layout)

    def login(self):
        login = self.login_input.text()
        password = self.password_input.text()

        rows = fetch_all(
            "SELECT id, login, role FROM users WHERE login=%s AND password=%s",
            (login, password)
        )

        if rows:
            add_audit_log(login, "Вход", "Система", "Пользователь вошёл в систему")

            self.main_window = MainWindow(rows[0])
            self.main_window.show()
            self.close()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")