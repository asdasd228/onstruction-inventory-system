from PyQt6.QtWidgets import QDialog, QLineEdit, QPushButton, QFormLayout, QComboBox, QDateEdit
from PyQt6.QtCore import QDate


class WriteOffDialog(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Списание оборудования")
        self.setFixedSize(500, 400)

        self.write_off_date = QDateEdit()
        self.write_off_date.setCalendarPopup(True)
        self.write_off_date.setDate(QDate.currentDate())

        self.reason = QComboBox()
        self.reason.addItems([
            "Физический износ",
            "Поломка",
            "Утеря",
            "Экономически нецелесообразный ремонт",
            "Моральное устаревание",
            "Повреждение при эксплуатации"
        ])

        self.responsible_person = QLineEdit()
        self.residual_value = QLineEdit()
        self.residual_value.setPlaceholderText("Например: 2500")

        self.act_number = QLineEdit()
        self.act_number.setPlaceholderText("Например: АКТ-001")

        self.commission_decision = QLineEdit()
        self.commission_decision.setPlaceholderText("Например: списать в связи с износом")

        self.comment = QLineEdit()

        button = QPushButton("Списать")
        button.clicked.connect(self.accept)

        layout = QFormLayout()
        layout.addRow("Дата списания:", self.write_off_date)
        layout.addRow("Причина:", self.reason)
        layout.addRow("Ответственный:", self.responsible_person)
        layout.addRow("Остаточная стоимость:", self.residual_value)
        layout.addRow("Номер акта:", self.act_number)
        layout.addRow("Решение комиссии:", self.commission_decision)
        layout.addRow("Комментарий:", self.comment)
        layout.addRow(button)

        self.setLayout(layout)

    def get_data(self):
        residual_value = self.residual_value.text().replace(",", ".").strip()
        if residual_value == "":
            residual_value = "0"

        return (
            self.write_off_date.date().toString("yyyy-MM-dd"),
            self.reason.currentText(),
            self.responsible_person.text(),
            self.comment.text(),
            float(residual_value),
            self.commission_decision.text(),
            self.act_number.text()
        )