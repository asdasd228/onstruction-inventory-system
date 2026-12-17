from PyQt6.QtWidgets import QDialog, QLineEdit, QPushButton, QFormLayout


class EmployeeDialog(QDialog):
    def __init__(self, row=None):
        super().__init__()

        self.setWindowTitle("Сотрудник")
        self.setFixedSize(420, 260)

        self.name = QLineEdit()
        self.position = QLineEdit()
        self.department = QLineEdit()
        self.phone = QLineEdit()

        if row:
            self.name.setText(row[1])
            self.position.setText(row[2])
            self.department.setText(row[3])
            self.phone.setText(row[4])

        button = QPushButton("Сохранить")
        button.clicked.connect(self.accept)

        layout = QFormLayout()
        layout.addRow("ФИО:", self.name)
        layout.addRow("Должность:", self.position)
        layout.addRow("Подразделение:", self.department)
        layout.addRow("Телефон:", self.phone)
        layout.addRow(button)

        self.setLayout(layout)

    def get_data(self):
        return (
            self.name.text(),
            self.position.text(),
            self.department.text(),
            self.phone.text()
        )