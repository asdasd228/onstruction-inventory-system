from PyQt6.QtWidgets import QDialog, QLabel, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView

from utils.db_utils import fetch_all


class EquipmentInfoDialog(QDialog):
    def __init__(self, equipment_id):
        super().__init__()

        self.setWindowTitle("Карточка оборудования")
        self.setFixedSize(850, 700)

        equipment = fetch_all("""
            SELECT name, category, inventory_number, status, location,
                   responsible_person, comment, usage_days_after_service, service_interval_days
            FROM equipment
            WHERE id = %s
        """, (equipment_id,))[0]

        title = QLabel(equipment[0])
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1e3a8a;")

        info = QLabel(
            f"Категория: {equipment[1]}\n"
            f"Инвентарный номер: {equipment[2]}\n"
            f"Статус: {equipment[3]}\n"
            f"Местоположение: {equipment[4]}\n"
            f"Ответственный: {equipment[5]}\n"
            f"Комментарий: {equipment[6]}\n"
            f"Дней эксплуатации после обслуживания: {equipment[7]}\n"
            f"Интервал обслуживания: {equipment[8]} дней"
        )

        info.setStyleSheet("background-color: white; padding: 12px; border-radius: 8px;")

        history_table = QTableWidget()
        history_table.setColumnCount(5)
        history_table.setHorizontalHeaderLabels([
            "Сотрудник", "Дата выдачи", "План возврата", "Дата возврата", "Статус"
        ])
        history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        history = fetch_all("""
            SELECT employee_name, issue_date, planned_return_date, return_date, status
            FROM issuance
            WHERE equipment_id = %s
            ORDER BY id DESC
        """, (equipment_id,))

        history_table.setRowCount(len(history))
        for r, row in enumerate(history):
            for c, value in enumerate(row):
                history_table.setItem(r, c, QTableWidgetItem(str(value) if value else ""))

        service_table = QTableWidget()
        service_table.setColumnCount(5)
        service_table.setHorizontalHeaderLabels([
            "Дата", "Тип работ", "Описание", "Исполнитель", "Статус"
        ])
        service_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        services = fetch_all("""
            SELECT service_date, service_type, description, contractor, status
            FROM maintenance
            WHERE equipment_id = %s
            ORDER BY id DESC
        """, (equipment_id,))

        service_table.setRowCount(len(services))
        for r, row in enumerate(services):
            for c, value in enumerate(row):
                service_table.setItem(r, c, QTableWidgetItem(str(value) if value else ""))

        write_off_table = QTableWidget()
        write_off_table.setColumnCount(5)
        write_off_table.setHorizontalHeaderLabels([
            "Дата", "Причина", "Ответственный", "Остаточная стоимость", "Акт"
        ])
        write_off_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        write_offs = fetch_all("""
            SELECT write_off_date, reason, responsible_person, residual_value, act_number
            FROM write_offs
            WHERE equipment_id = %s
            ORDER BY id DESC
        """, (equipment_id,))

        write_off_table.setRowCount(len(write_offs))
        for r, row in enumerate(write_offs):
            for c, value in enumerate(row):
                write_off_table.setItem(r, c, QTableWidgetItem(str(value) if value else ""))

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addWidget(info)

        layout.addWidget(QLabel("История выдачи"))
        layout.addWidget(history_table)

        layout.addWidget(QLabel("История обслуживания"))
        layout.addWidget(service_table)

        layout.addWidget(QLabel("История списания"))
        layout.addWidget(write_off_table)

        self.setLayout(layout)