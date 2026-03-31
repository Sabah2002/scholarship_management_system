from model.db import get_connection


def register_student(name, email, password, gender, caste, dob, phone, address, institution):
    db = get_connection()
    cursor = db.cursor()

    query = """
    INSERT INTO student_registration
    (name, email, password, gender, caste, dob, phone, address, institution)
    VALUES ( %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    cursor.execute(query, (
    name, email, password, gender, caste, dob, phone, address, institution))

    db.commit()
    cursor.close()
    db.close()
    
def check_student_login(name, password):
    db = get_connection()
    cursor = db.cursor()

    query = "SELECT * FROM student_registration WHERE name=%s AND password=%s"
    cursor.execute(query, (name, password))

    student = cursor.fetchone()

    cursor.close()
    db.close()

    return student