from utils.db_utils import execute_query


def add_audit_log(user_login, action_type, object_type, description):
    execute_query("""
        INSERT INTO audit_log 
        (user_login, action_type, object_type, description)
        VALUES (%s, %s, %s, %s)
    """, (user_login, action_type, object_type, description))