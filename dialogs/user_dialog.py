from PyQt6.QtWidgets import QDialog, QLineEdit, QPushButton, QFormLayout, QComboBox


class UserDialog(QDialog):
    def __init__(self, row=None):
        super().__init__()

        self.setWindowTitle("Пользователь")
        self.setFixedSize(420, 240)

        self.login = QLineEdit()
        self.password = QLineEdit()

        self.role = QComboBox()
        self.role.addItems([
            "Администратор",
            "Кладовщик",
            "Руководитель"
        ])

        if row:
            self.login.setText(row[1])
            self.password.setText(row[2])
            self.role.setCurrentText(row[3])

        button = QPushButton("Сохранить")
        button.clicked.connect(self.accept)

        layout = QFormLayout()
        layout.addRow("Логин:", self.login)
        layout.addRow("Пароль:", self.password)
        layout.addRow("Роль:", self.role)
        layout.addRow(button)

        self.setLayout(layout)

    def get_data(self):
        return (
            self.login.text(),
            self.password.text(),
            self.role.currentText()
        )