from PyQt6.QtWidgets import QDialog, QLineEdit, QPushButton, QFormLayout, QComboBox

from utils.db_utils import fetch_all


class EquipmentDialog(QDialog):
    def __init__(self, equipment=None):
        super().__init__()

        self.setWindowTitle("Карточка оборудования")
        self.setFixedSize(500, 450)

        self.name_input = QLineEdit()
        self.category_input = QComboBox()
        self.inventory_input = QLineEdit()
        self.status_input = QComboBox()
        self.location_input = QLineEdit()
        self.responsible_input = QLineEdit()
        self.comment_input = QLineEdit()
        self.service_interval_input = QLineEdit()

        categories = fetch_all("SELECT name FROM categories ORDER BY name")
        self.category_input.addItems([c[0] for c in categories])

        self.status_input.addItems([
            "На складе",
            "Выдано",
            "На ремонте",
            "На обслуживании",
            "Требуется обслуживание",
            "Списано"
        ])

        if equipment:
            self.name_input.setText(equipment[1])
            self.category_input.setCurrentText(equipment[2])
            self.inventory_input.setText(equipment[3])
            self.status_input.setCurrentText(equipment[4])
            self.location_input.setText(equipment[5])
            self.responsible_input.setText(equipment[6])
            self.comment_input.setText(equipment[7])
            self.service_interval_input.setText(str(equipment[9]) if len(equipment) > 9 else "30")
        else:
            self.service_interval_input.setText("30")

        button = QPushButton("Сохранить")
        button.clicked.connect(self.accept)

        layout = QFormLayout()
        layout.addRow("Наименование:", self.name_input)
        layout.addRow("Категория:", self.category_input)
        layout.addRow("Инвентарный номер:", self.inventory_input)
        layout.addRow("Статус:", self.status_input)
        layout.addRow("Местоположение:", self.location_input)
        layout.addRow("Ответственный:", self.responsible_input)
        layout.addRow("Комментарий:", self.comment_input)
        layout.addRow("Интервал обслуживания, дней:", self.service_interval_input)
        layout.addRow(button)

        self.setLayout(layout)

    def get_data(self):
        interval = self.service_interval_input.text().strip()
        if interval == "":
            interval = "30"

        return (
            self.name_input.text(),
            self.category_input.currentText(),
            self.inventory_input.text(),
            self.status_input.currentText(),
            self.location_input.text(),
            self.responsible_input.text(),
            self.comment_input.text(),
            int(interval)
        )