from model.db import get_connection


def apply_for_scholarship(student_id,student_name, scholarship_id, title, amount, status):

    db = get_connection()
    cursor = db.cursor()

    query = """
    INSERT INTO application_new 
    (student_id, student_name,scholarship_id, scholarship_title, amount, status)
    VALUES (%s,%s,%s,%s,%s,%s)
    """

    cursor.execute(query,(student_id,student_name, scholarship_id, title, amount, status))
    db.commit()

    cursor.close()
    db.close()


def get_student_applications(student_id):

    db = get_connection()
    cursor = db.cursor()

    query = """
    SELECT s.title, s.amount, a.status, a.applied_date
    FROM application_new a
    JOIN scholarships s ON a.scholarship_id = s.id
    WHERE a.student_id = %s
    """

    cursor.execute(query,(student_id,))
    applications = cursor.fetchall()

    cursor.close()
    db.close()

    return applications


def get_all_applications():

    db = get_connection()
    cursor = db.cursor()

    query = """
    SELECT id,student_name, scholarship_id, scholarship_title, amount, applied_date, status 
    FROM application_new
    """

    cursor.execute(query)
    data = cursor.fetchall()

    cursor.close()
    db.close()

    return data


def update_application_status(id, status):

    db = get_connection()
    cursor = db.cursor()

    query = """
    UPDATE application_new
    SET status=%s
    WHERE id=%s
    """

    cursor.execute(query,(status,id))
    db.commit()

    cursor.close()
    db.close()