from mysql.connector import IntegrityError

def create_user(user_data, db):
    """Insert a user using the supplied MySQL connection."""
    cursor = db.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (user_data["name"], user_data["email"], user_data["password"]),
        )
        db.commit()
        return str(cursor.lastrowid)
    except IntegrityError:
        db.rollback()
        raise
    finally:
        cursor.close()
