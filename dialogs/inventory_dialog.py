from PyQt6.QtWidgets import QDialog, QLineEdit, QPushButton, QFormLayout, QComboBox


class InventoryDialog(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Проведение инвентаризации")
        self.setFixedSize(420, 230)

        self.actual_status = QComboBox()
        self.actual_status.addItems([
            "В наличии",
            "Отсутствует",
            "Повреждено",
            "Требует ремонта"
        ])

        self.result = QComboBox()
        self.result.addItems([
            "Соответствует",
            "Недостача",
            "Повреждение",
            "Требуется уточнение"
        ])

        self.comment = QLineEdit()

        button = QPushButton("Сохранить проверку")
        button.clicked.connect(self.accept)

        layout = QFormLayout()
        layout.addRow("Фактическое состояние:", self.actual_status)
        layout.addRow("Результат:", self.result)
        layout.addRow("Комментарий:", self.comment)
        layout.addRow(button)

        self.setLayout(layout)

    def get_data(self):
        return (
            self.actual_status.currentText(),
            self.result.currentText(),
            self.comment.text()
        )