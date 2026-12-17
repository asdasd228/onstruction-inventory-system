import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT


DB_NAME = os.getenv("DB_NAME", "inventory_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5433")


def create_database():
    conn = psycopg2.connect(
        dbname="postgres",
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )

    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)

    cur = conn.cursor()

    cur.execute(
        f"SELECT 1 FROM pg_database WHERE datname='{DB_NAME}'"
    )

    if not cur.fetchone():
        cur.execute(f"CREATE DATABASE {DB_NAME}")

    cur.close()
    conn.close()


def get_connection():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )


def add_column_if_not_exists(cur, table, column, column_type):
    cur.execute(f"""
        ALTER TABLE {table}
        ADD COLUMN IF NOT EXISTS {column} {column_type};
    """)


def init_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            login VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(100) NOT NULL,
            role VARCHAR(50) NOT NULL
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id SERIAL PRIMARY KEY,
            full_name VARCHAR(150) NOT NULL,
            position VARCHAR(100),
            department VARCHAR(100),
            phone VARCHAR(30)
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) UNIQUE NOT NULL,
            description TEXT
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS equipment (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            category VARCHAR(100),
            inventory_number VARCHAR(50) UNIQUE NOT NULL,
            status VARCHAR(50),
            location VARCHAR(100),
            responsible_person VARCHAR(100),
            comment TEXT,
            usage_days_after_service INTEGER DEFAULT 0,
            service_interval_days INTEGER DEFAULT 30
        );
    """)

    add_column_if_not_exists(cur, "equipment", "responsible_person", "VARCHAR(100)")
    add_column_if_not_exists(cur, "equipment", "comment", "TEXT")
    add_column_if_not_exists(cur, "equipment", "usage_days_after_service", "INTEGER DEFAULT 0")
    add_column_if_not_exists(cur, "equipment", "service_interval_days", "INTEGER DEFAULT 30")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS issuance (
            id SERIAL PRIMARY KEY,
            equipment_id INTEGER REFERENCES equipment(id) ON DELETE CASCADE,
            employee_name VARCHAR(150),
            issue_date DATE DEFAULT CURRENT_DATE,
            planned_return_date DATE,
            return_date DATE,
            status VARCHAR(50)
        );
    """)

    add_column_if_not_exists(cur, "issuance", "planned_return_date", "DATE")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS inventory_checks (
            id SERIAL PRIMARY KEY,
            equipment_id INTEGER REFERENCES equipment(id) ON DELETE CASCADE,
            check_date DATE DEFAULT CURRENT_DATE,
            actual_status VARCHAR(100),
            result VARCHAR(100),
            comment TEXT
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS maintenance (
            id SERIAL PRIMARY KEY,
            equipment_id INTEGER REFERENCES equipment(id) ON DELETE CASCADE,
            service_date DATE,
            service_type VARCHAR(100),
            description TEXT,
            contractor VARCHAR(150),
            cost NUMERIC(12, 2) DEFAULT 0,
            status VARCHAR(50)
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS write_offs (
            id SERIAL PRIMARY KEY,
            equipment_id INTEGER REFERENCES equipment(id) ON DELETE CASCADE,
            write_off_date DATE,
            reason TEXT,
            responsible_person VARCHAR(150),
            comment TEXT,
            residual_value NUMERIC(12, 2) DEFAULT 0,
            commission_decision TEXT,
            act_number VARCHAR(100)
        );
    """)

    add_column_if_not_exists(cur, "write_offs", "residual_value", "NUMERIC(12, 2) DEFAULT 0")
    add_column_if_not_exists(cur, "write_offs", "commission_decision", "TEXT")
    add_column_if_not_exists(cur, "write_offs", "act_number", "VARCHAR(100)")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id SERIAL PRIMARY KEY,
            action_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_login VARCHAR(100),
            action_type VARCHAR(100),
            object_type VARCHAR(100),
            description TEXT
        );
    """)

    # Demo accounts are optional and only created when configured explicitly.
    # IMPORTANT: Passwords are stored in plaintext in this educational prototype.
    users = []
    for login, env_var, role in [
        ("admin", "DEMO_ADMIN_PASSWORD", "Администратор"),
        ("sklad", "DEMO_STOREKEEPER_PASSWORD", "Кладовщик"),
        ("manager", "DEMO_MANAGER_PASSWORD", "Руководитель"),
    ]:
        password = os.getenv(env_var)
        if password:
            users.append((login, password, role))

    for login, password, role in users:
        cur.execute("""
            INSERT INTO users (login, password, role)
            VALUES (%s, %s, %s)
            ON CONFLICT (login) DO NOTHING;
        """, (login, password, role))

    categories = [
        ("Инструмент", "Ручной и электроинструмент"),
        ("Оборудование", "Строительное оборудование"),
        ("Измерительное оборудование", "Приборы контроля и измерения"),
        ("Расходные материалы", "Материалы, используемые в процессе работ"),
        ("Спецтехника", "Техника и крупное оборудование")
    ]

    for name, description in categories:
        cur.execute("""
            INSERT INTO categories (name, description)
            VALUES (%s, %s)
            ON CONFLICT (name) DO NOTHING;
        """, (name, description))

    employees = [
        ("Иванов Иван Иванович", "Прораб", "Строительный участок №1", "+7 900 111-11-11"),
        ("Петров Пётр Петрович", "Монтажник", "Строительный участок №1", "+7 900 222-22-22"),
        ("Сидоров Алексей Николаевич", "Инженер", "Технический отдел", "+7 900 333-33-33")
    ]

    for full_name, position, department, phone in employees:
        cur.execute("""
            INSERT INTO employees (full_name, position, department, phone)
            SELECT %s, %s, %s, %s
            WHERE NOT EXISTS (
                SELECT 1 FROM employees WHERE full_name = %s
            );
        """, (full_name, position, department, phone, full_name))

    cur.execute("""
        INSERT INTO equipment 
        (name, category, inventory_number, status, location, responsible_person,
         comment, usage_days_after_service, service_interval_days)
        VALUES
        ('Перфоратор Bosch', 'Инструмент', 'INV-001', 'На складе', 'Основной склад', '', 'Исправен', 0, 30),
        ('Лазерный уровень', 'Измерительное оборудование', 'INV-002', 'На складе', 'Основной склад', '', 'Исправен', 0, 30),
        ('Бетономешалка', 'Оборудование', 'INV-003', 'На складе', 'Склад техники', '', 'Требуется осмотр', 0, 30)
        ON CONFLICT (inventory_number) DO NOTHING;
    """)

    conn.commit()
    cur.close()
    conn.close()