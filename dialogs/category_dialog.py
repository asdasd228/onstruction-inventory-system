from PyQt6.QtWidgets import QDialog, QLineEdit, QPushButton, QFormLayout


class CategoryDialog(QDialog):
    def __init__(self, row=None):
        super().__init__()

        self.setWindowTitle("Категория")
        self.setFixedSize(420, 200)

        self.name = QLineEdit()
        self.description = QLineEdit()

        if row:
            self.name.setText(row[1])
            self.description.setText(row[2])

        button = QPushButton("Сохранить")
        button.clicked.connect(self.accept)

        layout = QFormLayout()
        layout.addRow("Название:", self.name)
        layout.addRow("Описание:", self.description)
        layout.addRow(button)

        self.setLayout(layout)

    def get_data(self):
        return (
            self.name.text(),
            self.description.text()
        )