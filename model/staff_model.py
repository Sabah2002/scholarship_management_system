from model.db import get_connection

def register_staff(name, email, phone, department,staff_id,password):
    db = get_connection()
    cursor = db.cursor()

    query = """
    INSERT INTO staff_registration
    (name, email, phone, department, staff_id, password)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor.execute(query,(name, email, phone, department,staff_id,password))

    db.commit()
    cursor.close()
    db.close()

def check_staff_login(staff_id,password):
    db = get_connection()
    cursor = db.cursor()

    query = "SELECT * FROM staff_registration WHERE staff_id=%s AND password=%s"
    cursor.execute(query,(staff_id,password))

    staff = cursor.fetchone()

    cursor.close()
    db.close()

    return staff