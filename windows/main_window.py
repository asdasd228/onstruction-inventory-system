import os
import qrcode
from openpyxl import Workbook

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QMessageBox, QTabWidget, QFileDialog, QHeaderView
)
from PyQt6.QtCore import Qt

from utils.db_utils import fetch_all, execute_query
from utils.audit import add_audit_log

from dialogs.equipment_dialog import EquipmentDialog
from dialogs.issue_dialog import IssueDialog
from dialogs.inventory_dialog import InventoryDialog
from dialogs.maintenance_dialog import MaintenanceDialog
from dialogs.write_off_dialog import WriteOffDialog
from dialogs.employee_dialog import EmployeeDialog
from dialogs.category_dialog import CategoryDialog
from dialogs.user_dialog import UserDialog

from windows.equipment_info_window import EquipmentInfoDialog


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()

        self.user = user
        self.role = user[2]

        self.setWindowTitle("Информационная система инвентаризации строительной компании")
        self.setGeometry(80, 40, 1400, 800)

        self.tabs = QTabWidget()

        self.equipment_table = QTableWidget()
        self.issuance_table = QTableWidget()
        self.inventory_table = QTableWidget()
        self.maintenance_table = QTableWidget()
        self.write_off_table = QTableWidget()
        self.overdue_table = QTableWidget()
        self.report_table = QTableWidget()
        self.employees_table = QTableWidget()
        self.categories_table = QTableWidget()
        self.users_table = QTableWidget()
        self.audit_table = QTableWidget()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по оборудованию")

        self.admin_buttons = []
        self.storekeeper_buttons = []

        self.create_equipment_tab()
        self.create_issuance_tab()
        self.create_inventory_tab()
        self.create_maintenance_tab()
        self.create_write_off_tab()
        self.create_overdue_tab()
        self.create_report_tab()
        self.create_employees_tab()
        self.create_categories_tab()
        self.create_users_tab()
        self.create_audit_tab()

        header = QLabel(f"Пользователь: {user[1]} | Роль: {user[2]}")
        header.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #1e3a8a; padding: 8px;"
        )

        layout = QVBoxLayout()
        layout.addWidget(header)
        layout.addWidget(self.tabs)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.apply_role_permissions()
        self.load_all()

    def style_table(self, table):
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

    def fill_table(self, table, rows):
        table.setRowCount(len(rows))

        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                item = QTableWidgetItem(str(value) if value is not None else "")

                text = str(value)

                if text == "На складе":
                    item.setBackground(Qt.GlobalColor.green)

                elif text == "Выдано":
                    item.setBackground(Qt.GlobalColor.cyan)

                elif text in ["На ремонте", "На обслуживании", "Запланировано"]:
                    item.setBackground(Qt.GlobalColor.yellow)

                elif text in ["Требуется обслуживание", "Списано", "Недостача", "Повреждение"]:
                    item.setBackground(Qt.GlobalColor.red)

                elif text in ["Выполнено", "Соответствует", "Возвращено"]:
                    item.setBackground(Qt.GlobalColor.green)

                table.setItem(r, c, item)

    def create_equipment_tab(self):
        tab = QWidget()

        search_button = QPushButton("Найти")
        search_button.clicked.connect(self.load_equipment)

        reset_button = QPushButton("Сбросить")
        reset_button.clicked.connect(self.reset_search)

        add_button = QPushButton("Добавить")
        add_button.clicked.connect(self.add_equipment)

        edit_button = QPushButton("Редактировать")
        edit_button.clicked.connect(self.edit_equipment)

        delete_button = QPushButton("Удалить")
        delete_button.clicked.connect(self.delete_equipment)

        issue_button = QPushButton("Выдать")
        issue_button.clicked.connect(self.issue_equipment)

        return_button = QPushButton("Вернуть")
        return_button.clicked.connect(self.return_equipment)

        inventory_button = QPushButton("Инвентаризация")
        inventory_button.clicked.connect(self.add_inventory_check)

        maintenance_button = QPushButton("На обслуживание")
        maintenance_button.clicked.connect(self.add_maintenance)

        write_off_button = QPushButton("Списать")
        write_off_button.clicked.connect(self.write_off_equipment)

        qr_button = QPushButton("QR-код")
        qr_button.clicked.connect(self.generate_qr)

        info_button = QPushButton("Карточка")
        info_button.clicked.connect(self.show_equipment_info)

        self.admin_buttons += [add_button, edit_button, delete_button, write_off_button]
        self.storekeeper_buttons += [
            issue_button,
            return_button,
            inventory_button,
            maintenance_button
        ]

        top = QHBoxLayout()
        top.addWidget(self.search_input)
        top.addWidget(search_button)
        top.addWidget(reset_button)

        buttons = QHBoxLayout()
        for b in [
            add_button, edit_button, delete_button,
            issue_button, return_button, inventory_button,
            maintenance_button, write_off_button,
            qr_button, info_button
        ]:
            buttons.addWidget(b)

        self.equipment_table.setColumnCount(10)
        self.equipment_table.setHorizontalHeaderLabels([
            "ID", "Наименование", "Категория", "Инв. номер",
            "Статус", "Местоположение", "Ответственный", "Комментарий",
            "Дней эксплуатации", "Интервал ТО"
        ])
        self.style_table(self.equipment_table)

        layout = QVBoxLayout()
        layout.addLayout(top)
        layout.addLayout(buttons)
        layout.addWidget(self.equipment_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Оборудование")

    def create_issuance_tab(self):
        tab = QWidget()

        button = QPushButton("Обновить")
        button.clicked.connect(self.load_issuance)

        self.issuance_table.setColumnCount(8)
        self.issuance_table.setHorizontalHeaderLabels([
            "ID", "Оборудование", "Инв. номер", "Сотрудник",
            "Дата выдачи", "План возврата", "Дата возврата", "Статус"
        ])
        self.style_table(self.issuance_table)

        layout = QVBoxLayout()
        layout.addWidget(button)
        layout.addWidget(self.issuance_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Журнал выдачи")

    def create_inventory_tab(self):
        tab = QWidget()

        button = QPushButton("Обновить")
        button.clicked.connect(self.load_inventory)

        self.inventory_table.setColumnCount(7)
        self.inventory_table.setHorizontalHeaderLabels([
            "ID", "Оборудование", "Инв. номер", "Дата проверки",
            "Фактическое состояние", "Результат", "Комментарий"
        ])
        self.style_table(self.inventory_table)

        layout = QVBoxLayout()
        layout.addWidget(button)
        layout.addWidget(self.inventory_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Инвентаризация")

    def create_maintenance_tab(self):
        tab = QWidget()

        button = QPushButton("Обновить")
        button.clicked.connect(self.load_maintenance)

        self.maintenance_table.setColumnCount(8)
        self.maintenance_table.setHorizontalHeaderLabels([
            "ID", "Оборудование", "Инв. номер", "Дата",
            "Тип работ", "Описание", "Исполнитель", "Статус"
        ])
        self.style_table(self.maintenance_table)

        layout = QVBoxLayout()
        layout.addWidget(button)
        layout.addWidget(self.maintenance_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Обслуживание")

    def create_write_off_tab(self):
        tab = QWidget()

        button = QPushButton("Обновить")
        button.clicked.connect(self.load_write_offs)

        self.write_off_table.setColumnCount(10)
        self.write_off_table.setHorizontalHeaderLabels([
            "ID", "Оборудование", "Инв. номер", "Дата списания",
            "Причина", "Ответственный", "Комментарий",
            "Остаточная стоимость", "Решение комиссии", "Номер акта"
        ])
        self.style_table(self.write_off_table)

        layout = QVBoxLayout()
        layout.addWidget(button)
        layout.addWidget(self.write_off_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Списание")

    def create_overdue_tab(self):
        tab = QWidget()

        button = QPushButton("Обновить")
        button.clicked.connect(self.load_overdue)

        self.overdue_table.setColumnCount(6)
        self.overdue_table.setHorizontalHeaderLabels([
            "ID выдачи", "Оборудование", "Инв. номер",
            "Сотрудник", "Дата выдачи", "План возврата"
        ])
        self.style_table(self.overdue_table)

        layout = QVBoxLayout()
        layout.addWidget(button)
        layout.addWidget(self.overdue_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Просрочки")

    def create_report_tab(self):
        tab = QWidget()

        export_button = QPushButton("Экспорт отчёта в Excel")
        export_button.clicked.connect(self.export_report)

        self.report_table.setColumnCount(2)
        self.report_table.setHorizontalHeaderLabels([
            "Показатель", "Значение"
        ])
        self.style_table(self.report_table)

        layout = QVBoxLayout()
        layout.addWidget(export_button)
        layout.addWidget(self.report_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Отчёты")

    def create_employees_tab(self):
        tab = QWidget()

        add = QPushButton("Добавить")
        edit = QPushButton("Редактировать")
        delete = QPushButton("Удалить")
        refresh = QPushButton("Обновить")

        add.clicked.connect(self.add_employee)
        edit.clicked.connect(self.edit_employee)
        delete.clicked.connect(self.delete_employee)
        refresh.clicked.connect(self.load_employees)

        self.admin_buttons += [add, edit, delete]

        buttons = QHBoxLayout()
        for b in [add, edit, delete, refresh]:
            buttons.addWidget(b)

        self.employees_table.setColumnCount(5)
        self.employees_table.setHorizontalHeaderLabels([
            "ID", "ФИО", "Должность", "Подразделение", "Телефон"
        ])
        self.style_table(self.employees_table)

        layout = QVBoxLayout()
        layout.addLayout(buttons)
        layout.addWidget(self.employees_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Сотрудники")

    def create_categories_tab(self):
        tab = QWidget()

        add = QPushButton("Добавить")
        edit = QPushButton("Редактировать")
        delete = QPushButton("Удалить")
        refresh = QPushButton("Обновить")

        add.clicked.connect(self.add_category)
        edit.clicked.connect(self.edit_category)
        delete.clicked.connect(self.delete_category)
        refresh.clicked.connect(self.load_categories)

        self.admin_buttons += [add, edit, delete]

        buttons = QHBoxLayout()
        for b in [add, edit, delete, refresh]:
            buttons.addWidget(b)

        self.categories_table.setColumnCount(3)
        self.categories_table.setHorizontalHeaderLabels([
            "ID", "Название", "Описание"
        ])
        self.style_table(self.categories_table)

        layout = QVBoxLayout()
        layout.addLayout(buttons)
        layout.addWidget(self.categories_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Категории")

    def create_users_tab(self):
        tab = QWidget()

        add = QPushButton("Добавить")
        edit = QPushButton("Редактировать")
        delete = QPushButton("Удалить")
        refresh = QPushButton("Обновить")

        add.clicked.connect(self.add_user)
        edit.clicked.connect(self.edit_user)
        delete.clicked.connect(self.delete_user)
        refresh.clicked.connect(self.load_users)

        self.admin_buttons += [add, edit, delete]

        buttons = QHBoxLayout()
        for b in [add, edit, delete, refresh]:
            buttons.addWidget(b)

        self.users_table.setColumnCount(4)
        self.users_table.setHorizontalHeaderLabels([
            "ID", "Логин", "Пароль", "Роль"
        ])
        self.style_table(self.users_table)

        layout = QVBoxLayout()
        layout.addLayout(buttons)
        layout.addWidget(self.users_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Пользователи")

    def create_audit_tab(self):
        tab = QWidget()

        refresh = QPushButton("Обновить")
        refresh.clicked.connect(self.load_audit)

        self.audit_table.setColumnCount(6)
        self.audit_table.setHorizontalHeaderLabels([
            "ID", "Дата", "Пользователь", "Действие", "Объект", "Описание"
        ])
        self.style_table(self.audit_table)

        layout = QVBoxLayout()
        layout.addWidget(refresh)
        layout.addWidget(self.audit_table)

        tab.setLayout(layout)
        self.tabs.addTab(tab, "Журнал аудита")

    def apply_role_permissions(self):
        if self.role == "Руководитель":
            for b in self.admin_buttons + self.storekeeper_buttons:
                b.setEnabled(False)

        if self.role == "Кладовщик":
            for b in self.admin_buttons:
                b.setEnabled(False)

    def load_all(self):
        self.load_equipment()
        self.load_issuance()
        self.load_inventory()
        self.load_maintenance()
        self.load_write_offs()
        self.load_overdue()
        self.load_report()
        self.load_employees()
        self.load_categories()
        self.load_users()
        self.load_audit()

    def reset_search(self):
        self.search_input.clear()
        self.load_equipment()

    def load_equipment(self):
        search = self.search_input.text()

        if search:
            rows = fetch_all("""
                SELECT id, name, category, inventory_number, status,
                       location, responsible_person, comment,
                       usage_days_after_service, service_interval_days
                FROM equipment
                WHERE name ILIKE %s
                   OR category ILIKE %s
                   OR inventory_number ILIKE %s
                   OR responsible_person ILIKE %s
                ORDER BY id
            """, (
                f"%{search}%",
                f"%{search}%",
                f"%{search}%",
                f"%{search}%"
            ))
        else:
            rows = fetch_all("""
                SELECT id, name, category, inventory_number, status,
                       location, responsible_person, comment,
                       usage_days_after_service, service_interval_days
                FROM equipment
                ORDER BY id
            """)

        self.fill_table(self.equipment_table, rows)

    def load_issuance(self):
        rows = fetch_all("""
            SELECT i.id, e.name, e.inventory_number, i.employee_name,
                   i.issue_date, i.planned_return_date, i.return_date, i.status
            FROM issuance i
            JOIN equipment e ON i.equipment_id = e.id
            ORDER BY i.id DESC
        """)

        self.fill_table(self.issuance_table, rows)

    def load_inventory(self):
        rows = fetch_all("""
            SELECT c.id, e.name, e.inventory_number, c.check_date,
                   c.actual_status, c.result, c.comment
            FROM inventory_checks c
            JOIN equipment e ON c.equipment_id = e.id
            ORDER BY c.id DESC
        """)

        self.fill_table(self.inventory_table, rows)

    def load_maintenance(self):
        rows = fetch_all("""
            SELECT m.id, e.name, e.inventory_number, m.service_date,
                   m.service_type, m.description, m.contractor, m.status
            FROM maintenance m
            JOIN equipment e ON m.equipment_id = e.id
            ORDER BY m.id DESC
        """)

        self.fill_table(self.maintenance_table, rows)

    def load_write_offs(self):
        rows = fetch_all("""
            SELECT w.id, e.name, e.inventory_number, w.write_off_date,
                   w.reason, w.responsible_person, w.comment,
                   w.residual_value, w.commission_decision, w.act_number
            FROM write_offs w
            JOIN equipment e ON w.equipment_id = e.id
            ORDER BY w.id DESC
        """)

        self.fill_table(self.write_off_table, rows)

    def load_overdue(self):
        rows = fetch_all("""
            SELECT i.id, e.name, e.inventory_number,
                   i.employee_name, i.issue_date, i.planned_return_date
            FROM issuance i
            JOIN equipment e ON i.equipment_id = e.id
            WHERE i.status = 'Выдано'
              AND i.planned_return_date IS NOT NULL
              AND i.planned_return_date < CURRENT_DATE
            ORDER BY i.planned_return_date
        """)

        self.fill_table(self.overdue_table, rows)

    def load_report(self):
        rows = [
            ("Всего единиц оборудования", fetch_all("SELECT COUNT(*) FROM equipment")[0][0]),
            ("На складе", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='На складе'")[0][0]),
            ("Выдано сотрудникам", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='Выдано'")[0][0]),
            ("На ремонте", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='На ремонте'")[0][0]),
            ("На обслуживании", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='На обслуживании'")[0][0]),
            ("Требуется обслуживание", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='Требуется обслуживание'")[0][0]),
            ("Списано", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='Списано'")[0][0]),
            ("Просрочено возвратов", fetch_all("""
                SELECT COUNT(*) FROM issuance
                WHERE status='Выдано'
                  AND planned_return_date < CURRENT_DATE
            """)[0][0]),
            ("Записей обслуживания", fetch_all("SELECT COUNT(*) FROM maintenance")[0][0]),
            ("Записей списания", fetch_all("SELECT COUNT(*) FROM write_offs")[0][0]),
            ("Стоимость списанного оборудования", fetch_all("""
                SELECT COALESCE(SUM(residual_value), 0)
                FROM write_offs
            """)[0][0]),
            ("Сотрудников в справочнике", fetch_all("SELECT COUNT(*) FROM employees")[0][0]),
            ("Категорий оборудования", fetch_all("SELECT COUNT(*) FROM categories")[0][0]),
            ("Проведено инвентаризаций", fetch_all("SELECT COUNT(*) FROM inventory_checks")[0][0]),
        ]

        self.fill_table(self.report_table, rows)

    def load_employees(self):
        rows = fetch_all("""
            SELECT id, full_name, position, department, phone
            FROM employees
            ORDER BY id
        """)

        self.fill_table(self.employees_table, rows)

    def load_categories(self):
        rows = fetch_all("""
            SELECT id, name, description
            FROM categories
            ORDER BY id
        """)

        self.fill_table(self.categories_table, rows)

    def load_users(self):
        rows = fetch_all("""
            SELECT id, login, password, role
            FROM users
            ORDER BY id
        """)

        self.fill_table(self.users_table, rows)

    def load_audit(self):
        rows = fetch_all("""
            SELECT id, action_date, user_login, action_type, object_type, description
            FROM audit_log
            ORDER BY id DESC
        """)

        self.fill_table(self.audit_table, rows)

    def selected_row(self, table, cols):
        row = table.currentRow()

        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите запись в таблице")
            return None

        return [
            table.item(row, c).text() if table.item(row, c) else ""
            for c in range(cols)
        ]

    def selected_equipment_id(self):
        row = self.selected_row(self.equipment_table, 10)
        return int(row[0]) if row else None

    def add_equipment(self):
        dialog = EquipmentDialog()

        if dialog.exec():
            data = dialog.get_data()

            execute_query("""
                INSERT INTO equipment 
                (name, category, inventory_number, status, location,
                 responsible_person, comment, service_interval_days)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, data)

            add_audit_log(
                self.user[1],
                "Добавление",
                "Оборудование",
                f"Добавлено оборудование: {data[0]}"
            )

            self.load_all()

    def edit_equipment(self):
        row = self.selected_row(self.equipment_table, 10)
        if not row:
            return

        dialog = EquipmentDialog(row)

        if dialog.exec():
            data = dialog.get_data()

            execute_query("""
                UPDATE equipment
                SET name=%s,
                    category=%s,
                    inventory_number=%s,
                    status=%s,
                    location=%s,
                    responsible_person=%s,
                    comment=%s,
                    service_interval_days=%s
                WHERE id=%s
            """, (*data, row[0]))

            add_audit_log(
                self.user[1],
                "Редактирование",
                "Оборудование",
                f"Изменено оборудование ID {row[0]}"
            )

            self.load_all()

    def delete_equipment(self):
        equipment_id = self.selected_equipment_id()

        if not equipment_id:
            return

        if QMessageBox.question(
            self,
            "Подтверждение",
            "Удалить выбранное оборудование?"
        ) == QMessageBox.StandardButton.Yes:

            execute_query(
                "DELETE FROM equipment WHERE id=%s",
                (equipment_id,)
            )

            add_audit_log(
                self.user[1],
                "Удаление",
                "Оборудование",
                f"Удалено оборудование ID {equipment_id}"
            )

            self.load_all()

    def issue_equipment(self):
        equipment_id = self.selected_equipment_id()
        row = self.selected_row(self.equipment_table, 10)

        if not equipment_id:
            return

        if row[4] in ["Выдано", "Списано", "На обслуживании", "Требуется обслуживание"]:
            QMessageBox.warning(
                self,
                "Ошибка",
                "Нельзя выдать оборудование с текущим статусом"
            )
            return

        dialog = IssueDialog()

        if dialog.exec():
            employee, planned_date = dialog.get_data()

            execute_query("""
                INSERT INTO issuance 
                (equipment_id, employee_name, planned_return_date, status)
                VALUES (%s, %s, %s, 'Выдано')
            """, (equipment_id, employee, planned_date))

            execute_query("""
                UPDATE equipment
                SET status='Выдано',
                    responsible_person=%s
                WHERE id=%s
            """, (employee, equipment_id))

            add_audit_log(
                self.user[1],
                "Выдача",
                "Оборудование",
                f"Оборудование ID {equipment_id} выдано сотруднику {employee}"
            )

            self.load_all()

    def return_equipment(self):
        equipment_id = self.selected_equipment_id()

        if not equipment_id:
            return

        active_issue = fetch_all("""
            SELECT id, issue_date
            FROM issuance
            WHERE equipment_id=%s AND status='Выдано'
            ORDER BY id DESC
            LIMIT 1
        """, (equipment_id,))

        used_days = 0

        if active_issue:
            issue_id = active_issue[0][0]

            result = fetch_all("""
                SELECT GREATEST((CURRENT_DATE - issue_date), 1)
                FROM issuance
                WHERE id=%s
            """, (issue_id,))

            used_days = int(result[0][0])

            execute_query("""
                UPDATE issuance
                SET status='Возвращено',
                    return_date=CURRENT_DATE
                WHERE id=%s
            """, (issue_id,))

        equipment_data = fetch_all("""
            SELECT usage_days_after_service, service_interval_days
            FROM equipment
            WHERE id=%s
        """, (equipment_id,))[0]

        old_days = equipment_data[0] or 0
        interval = equipment_data[1] or 30
        new_days = old_days + used_days

        if new_days >= interval:
            new_status = "Требуется обслуживание"
            message = (
                f"Оборудование возвращено.\n"
                f"Накоплено дней эксплуатации: {new_days}.\n"
                f"Требуется обслуживание."
            )
        else:
            new_status = "На складе"
            message = (
                f"Оборудование возвращено.\n"
                f"Дней эксплуатации после обслуживания: {new_days} из {interval}."
            )

        execute_query("""
            UPDATE equipment
            SET status=%s,
                responsible_person='',
                usage_days_after_service=%s
            WHERE id=%s
        """, (new_status, new_days, equipment_id))

        add_audit_log(
            self.user[1],
            "Возврат",
            "Оборудование",
            f"Оборудование ID {equipment_id} возвращено. Добавлено дней эксплуатации: {used_days}"
        )

        QMessageBox.information(self, "Возврат оборудования", message)

        self.load_all()

    def add_inventory_check(self):
        equipment_id = self.selected_equipment_id()

        if not equipment_id:
            return

        dialog = InventoryDialog()

        if dialog.exec():
            data = dialog.get_data()

            execute_query("""
                INSERT INTO inventory_checks 
                (equipment_id, actual_status, result, comment)
                VALUES (%s, %s, %s, %s)
            """, (equipment_id, *data))

            add_audit_log(
                self.user[1],
                "Инвентаризация",
                "Оборудование",
                f"Проверено оборудование ID {equipment_id}"
            )

            self.load_all()

    def add_maintenance(self):
        equipment_id = self.selected_equipment_id()
        row = self.selected_row(self.equipment_table, 10)

        if not equipment_id:
            return

        if row[4] == "Списано":
            QMessageBox.warning(
                self,
                "Ошибка",
                "Списанное оборудование нельзя отправить на обслуживание"
            )
            return

        dialog = MaintenanceDialog()

        if dialog.exec():
            service_date, service_type, description, contractor, cost, status = dialog.get_data()

            execute_query("""
                INSERT INTO maintenance
                (equipment_id, service_date, service_type, description, contractor, cost, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                equipment_id,
                service_date,
                service_type,
                description,
                contractor,
                cost,
                status
            ))

            if status == "Выполнено":
                execute_query("""
                    UPDATE equipment
                    SET status='На складе',
                        usage_days_after_service=0,
                        comment='Обслуживание выполнено, счётчик эксплуатации сброшен'
                    WHERE id=%s
                """, (equipment_id,))

                message = "Обслуживание выполнено. Счётчик дней эксплуатации сброшен."
            else:
                execute_query("""
                    UPDATE equipment
                    SET status='На обслуживании'
                    WHERE id=%s
                """, (equipment_id,))

                message = "Оборудование отправлено на обслуживание."

            add_audit_log(
                self.user[1],
                "Обслуживание",
                "Оборудование",
                f"Добавлена запись обслуживания для оборудования ID {equipment_id}. Статус: {status}"
            )

            QMessageBox.information(self, "Обслуживание", message)

            self.load_all()

    def write_off_equipment(self):
        equipment_id = self.selected_equipment_id()
        row = self.selected_row(self.equipment_table, 10)

        if not equipment_id:
            return

        if row[4] == "Списано":
            QMessageBox.warning(
                self,
                "Ошибка",
                "Оборудование уже списано"
            )
            return

        confirm = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы действительно хотите списать выбранное оборудование?"
        )

        if confirm != QMessageBox.StandardButton.Yes:
            return

        dialog = WriteOffDialog()

        if dialog.exec():
            write_off_date, reason, responsible_person, comment, residual_value, commission_decision, act_number = dialog.get_data()

            execute_query("""
                INSERT INTO write_offs
                (equipment_id, write_off_date, reason, responsible_person,
                 comment, residual_value, commission_decision, act_number)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                equipment_id,
                write_off_date,
                reason,
                responsible_person,
                comment,
                residual_value,
                commission_decision,
                act_number
            ))

            execute_query("""
                UPDATE equipment
                SET status='Списано',
                    responsible_person=%s,
                    comment=%s
                WHERE id=%s
            """, (
                responsible_person,
                f"Списано. Причина: {reason}. Акт: {act_number}. {comment}",
                equipment_id
            ))

            add_audit_log(
                self.user[1],
                "Списание",
                "Оборудование",
                f"Списано оборудование ID {equipment_id}. Причина: {reason}. Акт: {act_number}"
            )

            QMessageBox.information(
                self,
                "Списание",
                "Оборудование списано и добавлено в журнал списания"
            )

            self.load_all()

    def generate_qr(self):
        row = self.selected_row(self.equipment_table, 10)

        if not row:
            return

        text = (
            f"ID: {row[0]}\n"
            f"Наименование: {row[1]}\n"
            f"Инвентарный номер: {row[3]}\n"
            f"Статус: {row[4]}\n"
            f"Дней эксплуатации: {row[8]}/{row[9]}"
        )

        img = qrcode.make(text)

        folder = "qr_codes"
        os.makedirs(folder, exist_ok=True)

        path = os.path.join(folder, f"{row[3]}.png")
        img.save(path)

        add_audit_log(
            self.user[1],
            "QR-код",
            "Оборудование",
            f"Создан QR-код для оборудования ID {row[0]}"
        )

        QMessageBox.information(
            self,
            "QR-код",
            f"QR-код сохранён:\n{path}"
        )

    def show_equipment_info(self):
        equipment_id = self.selected_equipment_id()

        if not equipment_id:
            return

        dialog = EquipmentInfoDialog(equipment_id)
        dialog.exec()

    def add_employee(self):
        dialog = EmployeeDialog()

        if dialog.exec():
            data = dialog.get_data()

            execute_query("""
                INSERT INTO employees 
                (full_name, position, department, phone)
                VALUES (%s, %s, %s, %s)
            """, data)

            add_audit_log(
                self.user[1],
                "Добавление",
                "Сотрудник",
                f"Добавлен сотрудник: {data[0]}"
            )

            self.load_all()

    def edit_employee(self):
        row = self.selected_row(self.employees_table, 5)

        if not row:
            return

        dialog = EmployeeDialog(row)

        if dialog.exec():
            data = dialog.get_data()

            execute_query("""
                UPDATE employees
                SET full_name=%s,
                    position=%s,
                    department=%s,
                    phone=%s
                WHERE id=%s
            """, (*data, row[0]))

            add_audit_log(
                self.user[1],
                "Редактирование",
                "Сотрудник",
                f"Изменён сотрудник ID {row[0]}"
            )

            self.load_all()

    def delete_employee(self):
        row = self.selected_row(self.employees_table, 5)

        if not row:
            return

        execute_query(
            "DELETE FROM employees WHERE id=%s",
            (row[0],)
        )

        add_audit_log(
            self.user[1],
            "Удаление",
            "Сотрудник",
            f"Удалён сотрудник ID {row[0]}"
        )

        self.load_all()

    def add_category(self):
        dialog = CategoryDialog()

        if dialog.exec():
            data = dialog.get_data()

            execute_query("""
                INSERT INTO categories 
                (name, description)
                VALUES (%s, %s)
            """, data)

            add_audit_log(
                self.user[1],
                "Добавление",
                "Категория",
                f"Добавлена категория: {data[0]}"
            )

            self.load_all()

    def edit_category(self):
        row = self.selected_row(self.categories_table, 3)

        if not row:
            return

        dialog = CategoryDialog(row)

        if dialog.exec():
            data = dialog.get_data()

            execute_query("""
                UPDATE categories
                SET name=%s,
                    description=%s
                WHERE id=%s
            """, (*data, row[0]))

            add_audit_log(
                self.user[1],
                "Редактирование",
                "Категория",
                f"Изменена категория ID {row[0]}"
            )

            self.load_all()

    def delete_category(self):
        row = self.selected_row(self.categories_table, 3)

        if not row:
            return

        execute_query(
            "DELETE FROM categories WHERE id=%s",
            (row[0],)
        )

        add_audit_log(
            self.user[1],
            "Удаление",
            "Категория",
            f"Удалена категория ID {row[0]}"
        )

        self.load_all()

    def add_user(self):
        dialog = UserDialog()

        if dialog.exec():
            data = dialog.get_data()

            execute_query("""
                INSERT INTO users 
                (login, password, role)
                VALUES (%s, %s, %s)
            """, data)

            add_audit_log(
                self.user[1],
                "Добавление",
                "Пользователь",
                f"Добавлен пользователь: {data[0]}"
            )

            self.load_all()

    def edit_user(self):
        row = self.selected_row(self.users_table, 4)

        if not row:
            return

        dialog = UserDialog(row)

        if dialog.exec():
            data = dialog.get_data()

            execute_query("""
                UPDATE users
                SET login=%s,
                    password=%s,
                    role=%s
                WHERE id=%s
            """, (*data, row[0]))

            add_audit_log(
                self.user[1],
                "Редактирование",
                "Пользователь",
                f"Изменён пользователь ID {row[0]}"
            )

            self.load_all()

    def delete_user(self):
        row = self.selected_row(self.users_table, 4)

        if not row:
            return

        execute_query(
            "DELETE FROM users WHERE id=%s",
            (row[0],)
        )

        add_audit_log(
            self.user[1],
            "Удаление",
            "Пользователь",
            f"Удалён пользователь ID {row[0]}"
        )

        self.load_all()

    def export_report(self):
        from datetime import datetime
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        from openpyxl.utils import get_column_letter

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить отчёт",
            "Отчет_по_оборудованию.xlsx",
            "Excel Files (*.xlsx)"
        )

        if not path:
            return

        wb = Workbook()
        wb.remove(wb.active)

        title_fill = PatternFill("solid", fgColor="D9EAF7")
        header_fill = PatternFill("solid", fgColor="BDD7EE")
        thin = Side(border_style="thin", color="000000")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)

        def style_sheet(ws):
            for row in ws.iter_rows():
                for cell in row:
                    cell.border = border
                    cell.alignment = Alignment(vertical="center", wrap_text=True)

            for column_cells in ws.columns:
                max_length = 0
                column = column_cells[0].column

                for cell in column_cells:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))

                ws.column_dimensions[get_column_letter(column)].width = max_length + 4

        def add_title(ws, title, columns_count):
            ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=columns_count)
            ws["A1"] = 'ООО "СтройИнвест"'
            ws["A1"].font = Font(size=14, bold=True)
            ws["A1"].alignment = Alignment(horizontal="center")
            ws["A1"].fill = title_fill

            ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=columns_count)
            ws["A2"] = title
            ws["A2"].font = Font(size=13, bold=True)
            ws["A2"].alignment = Alignment(horizontal="center")

            ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=columns_count)
            ws["A3"] = f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            ws["A3"].alignment = Alignment(horizontal="center")

            ws.append([])

        def add_headers(ws, headers):
            ws.append(headers)
            for cell in ws[ws.max_row]:
                cell.font = Font(bold=True)
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        def add_rows(ws, rows):
            for row in rows:
                ws.append(list(row))

        # Лист 1 — сводный отчёт
        ws = wb.create_sheet("Сводный отчёт")
        add_title(ws, "ОТЧЁТ ПО УЧЁТУ ОБОРУДОВАНИЯ", 2)
        add_headers(ws, ["Показатель", "Значение"])

        summary_rows = [
            ("Всего единиц оборудования", fetch_all("SELECT COUNT(*) FROM equipment")[0][0]),
            ("На складе", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='На складе'")[0][0]),
            ("Выдано сотрудникам", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='Выдано'")[0][0]),
            ("На ремонте", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='На ремонте'")[0][0]),
            ("На обслуживании", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='На обслуживании'")[0][0]),
            ("Требуется обслуживание", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='Требуется обслуживание'")[0][0]),
            ("Списано", fetch_all("SELECT COUNT(*) FROM equipment WHERE status='Списано'")[0][0]),
            ("Просрочено возвратов", fetch_all("""
                SELECT COUNT(*) FROM issuance
                WHERE status='Выдано'
                  AND planned_return_date < CURRENT_DATE
            """)[0][0]),
            ("Записей обслуживания", fetch_all("SELECT COUNT(*) FROM maintenance")[0][0]),
            ("Записей списания", fetch_all("SELECT COUNT(*) FROM write_offs")[0][0]),
            ("Общая остаточная стоимость списанного оборудования", fetch_all("""
                SELECT COALESCE(SUM(residual_value), 0)
                FROM write_offs
            """)[0][0]),
        ]

        add_rows(ws, summary_rows)
        ws.append([])
        ws.append(["Ответственный за формирование отчёта:", self.user[1]])
        ws.append(["Подпись:", "_____________________"])
        style_sheet(ws)

        # Лист 2 — оборудование
        ws = wb.create_sheet("Оборудование")
        add_title(ws, "РЕЕСТР ОБОРУДОВАНИЯ", 9)
        add_headers(ws, [
            "ID", "Наименование", "Категория", "Инвентарный номер",
            "Статус", "Местоположение", "Ответственный",
            "Дней эксплуатации", "Интервал ТО"
        ])

        equipment_rows = fetch_all("""
            SELECT id, name, category, inventory_number, status,
                   location, responsible_person,
                   usage_days_after_service, service_interval_days
            FROM equipment
            ORDER BY id
        """)

        add_rows(ws, equipment_rows)
        style_sheet(ws)

        # Лист 3 — просрочки
        ws = wb.create_sheet("Просрочки")
        add_title(ws, "ПРОСРОЧЕННЫЕ ВОЗВРАТЫ ОБОРУДОВАНИЯ", 6)
        add_headers(ws, [
            "ID выдачи", "Оборудование", "Инвентарный номер",
            "Сотрудник", "Дата выдачи", "Плановая дата возврата"
        ])

        overdue_rows = fetch_all("""
            SELECT i.id, e.name, e.inventory_number,
                   i.employee_name, i.issue_date, i.planned_return_date
            FROM issuance i
            JOIN equipment e ON i.equipment_id = e.id
            WHERE i.status='Выдано'
              AND i.planned_return_date < CURRENT_DATE
            ORDER BY i.planned_return_date
        """)

        add_rows(ws, overdue_rows)
        style_sheet(ws)

        # Лист 4 — обслуживание
        ws = wb.create_sheet("Обслуживание")
        add_title(ws, "ЖУРНАЛ ОБСЛУЖИВАНИЯ И РЕМОНТА", 8)
        add_headers(ws, [
            "ID", "Оборудование", "Инвентарный номер", "Дата",
            "Тип работ", "Описание", "Исполнитель", "Стоимость"
        ])

        maintenance_rows = fetch_all("""
            SELECT m.id, e.name, e.inventory_number, m.service_date,
                   m.service_type, m.description, m.contractor, m.cost
            FROM maintenance m
            JOIN equipment e ON m.equipment_id = e.id
            ORDER BY m.id DESC
        """)

        add_rows(ws, maintenance_rows)
        style_sheet(ws)

        # Лист 5 — списание
        ws = wb.create_sheet("Списание")
        add_title(ws, "ЖУРНАЛ СПИСАНИЯ ОБОРУДОВАНИЯ", 9)
        add_headers(ws, [
            "ID", "Оборудование", "Инвентарный номер", "Дата списания",
            "Причина", "Ответственный", "Остаточная стоимость",
            "Решение комиссии", "Номер акта"
        ])

        write_off_rows = fetch_all("""
            SELECT w.id, e.name, e.inventory_number, w.write_off_date,
                   w.reason, w.responsible_person, w.residual_value,
                   w.commission_decision, w.act_number
            FROM write_offs w
            JOIN equipment e ON w.equipment_id = e.id
            ORDER BY w.id DESC
        """)

        add_rows(ws, write_off_rows)
        style_sheet(ws)

        # Лист 6 — инвентаризация
        ws = wb.create_sheet("Инвентаризация")
        add_title(ws, "РЕЗУЛЬТАТЫ ИНВЕНТАРИЗАЦИИ", 7)
        add_headers(ws, [
            "ID", "Оборудование", "Инвентарный номер", "Дата проверки",
            "Фактическое состояние", "Результат", "Комментарий"
        ])

        inventory_rows = fetch_all("""
            SELECT c.id, e.name, e.inventory_number, c.check_date,
                   c.actual_status, c.result, c.comment
            FROM inventory_checks c
            JOIN equipment e ON c.equipment_id = e.id
            ORDER BY c.id DESC
        """)

        add_rows(ws, inventory_rows)
        style_sheet(ws)

        wb.save(path)

        add_audit_log(
            self.user[1],
            "Экспорт",
            "Отчёт",
            "Выполнен экспорт расширенного отчёта в Excel"
        )

        QMessageBox.information(
            self,
            "Успех",
            "Расширенный отчёт Excel успешно сформирован"
        )