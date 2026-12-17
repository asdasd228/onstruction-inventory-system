from PyQt6.QtWidgets import QDialog, QPushButton, QFormLayout, QComboBox, QDateEdit
from PyQt6.QtCore import QDate

from utils.db_utils import fetch_all


class IssueDialog(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Выдача оборудования")
        self.setFixedSize(430, 220)

        self.employee_box = QComboBox()
        employees = fetch_all("SELECT full_name FROM employees ORDER BY full_name")
        self.employee_box.addItems([e[0] for e in employees])

        self.planned_date = QDateEdit()
        self.planned_date.setCalendarPopup(True)
        self.planned_date.setDate(QDate.currentDate().addDays(7))

        button = QPushButton("Выдать")
        button.clicked.connect(self.accept)

        layout = QFormLayout()
        layout.addRow("Сотрудник:", self.employee_box)
        layout.addRow("Плановая дата возврата:", self.planned_date)
        layout.addRow(button)

        self.setLayout(layout)

    def get_data(self):
        return (
            self.employee_box.currentText(),
            self.planned_date.date().toString("yyyy-MM-dd")
        )