from model.db import get_connection


def insert_admin_login(username, password):
    db = get_connection()
    cursor = db.cursor()

    query = "INSERT INTO admin_login (username, password) VALUES (%s, %s)"
    cursor.execute(query, (username, password))
    db.commit()

    cursor.close()
    db.close()

def check_admin_login(username, password):
    from model.db import get_connection

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("""
        SELECT * FROM admin_registration
        WHERE username=%s AND password=%s
    """, (username, password))

    admin = cursor.fetchone()

    cursor.close()
    db.close()

    return admin

def insert_admin(username, email, password):
    from model.db import get_connection

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("""
        INSERT INTO admin_registration (username, email, password)
        VALUES (%s, %s, %s)
    """, (username, email, password))

    db.commit()
    cursor.close()
    db.close()