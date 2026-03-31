from model.db import get_connection


def add_scholarship(title, description, amount, deadline, max_applications):

    db = get_connection()
    cursor = db.cursor()

    query = """
    INSERT INTO scholarships (title, description, amount, deadline, max_applications)
    VALUES (%s, %s, %s, %s, %s)
    """

    cursor.execute(query, (title, description, amount, deadline, max_applications))
    db.commit()

    cursor.close()
    db.close()


def get_all_scholarships():

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM scholarships")

    scholarships = cursor.fetchall()

    cursor.close()
    db.close()

    return scholarships


def increase_application_count(id):

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("""
        UPDATE scholarships
        SET current_applications = current_applications + 1
        WHERE id = %s
    """, (id,))

    db.commit()

    cursor.close()
    db.close()