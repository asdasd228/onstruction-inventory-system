STYLE = """
QWidget {
    background-color: #f3f6fa;
    font-family: Segoe UI;
    font-size: 13px;
}

QLineEdit, QComboBox, QDateEdit {
    background-color: white;
    border: 1px solid #c8d0dc;
    border-radius: 6px;
    padding: 7px;
}

QPushButton {
    background-color: #2563eb;
    color: white;
    border: none;
    border-radius: 7px;
    padding: 8px 12px;
}

QPushButton:hover {
    background-color: #1d4ed8;
}

QTableWidget {
    background-color: white;
    border: 1px solid #d6dce5;
    border-radius: 8px;
    gridline-color: #e5e7eb;
}

QHeaderView::section {
    background-color: #e8eef8;
    padding: 7px;
    border: none;
    font-weight: bold;
}

QTabBar::tab {
    background: #e8eef8;
    padding: 10px 16px;
    margin-right: 3px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}

QTabBar::tab:selected {
    background: #2563eb;
    color: white;
}
"""