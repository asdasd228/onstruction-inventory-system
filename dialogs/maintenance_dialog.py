from PyQt6.QtWidgets import QDialog, QLineEdit, QPushButton, QFormLayout, QComboBox, QDateEdit
from PyQt6.QtCore import QDate


class MaintenanceDialog(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Обслуживание оборудования")
        self.setFixedSize(470, 350)

        self.service_date = QDateEdit()
        self.service_date.setCalendarPopup(True)
        self.service_date.setDate(QDate.currentDate())

        self.service_type = QComboBox()
        self.service_type.addItems([
            "Плановое обслуживание",
            "Ремонт",
            "Диагностика",
            "Замена расходников",
            "Проверка состояния"
        ])

        self.description = QLineEdit()
        self.contractor = QLineEdit()
        self.cost = QLineEdit()
        self.cost.setPlaceholderText("Например: 1500")

        self.status = QComboBox()
        self.status.addItems(["Запланировано", "Выполнено"])

        button = QPushButton("Сохранить")
        button.clicked.connect(self.accept)

        layout = QFormLayout()
        layout.addRow("Дата обслуживания:", self.service_date)
        layout.addRow("Тип работ:", self.service_type)
        layout.addRow("Описание:", self.description)
        layout.addRow("Исполнитель:", self.contractor)
        layout.addRow("Стоимость:", self.cost)
        layout.addRow("Статус:", self.status)
        layout.addRow(button)

        self.setLayout(layout)

    def get_data(self):
        cost_value = self.cost.text().replace(",", ".").strip()
        if cost_value == "":
            cost_value = "0"

        return (
            self.service_date.date().toString("yyyy-MM-dd"),
            self.service_type.currentText(),
            self.description.text(),
            self.contractor.text(),
            float(cost_value),
            self.status.currentText()
        )