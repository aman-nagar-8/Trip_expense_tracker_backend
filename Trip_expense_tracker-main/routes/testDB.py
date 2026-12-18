from fastapi import APIRouter, Depends, HTTPException
from database.connection import get_db

router = APIRouter(prefix="/test-db", tags=["Database Test"])

@router.get("/")
def test_db_connection(db=Depends(get_db)):
    cursor = db.cursor()
    try:
        cursor.execute("SELECT DATABASE()")
        database_name = cursor.fetchone()[0]
        cursor.execute("SHOW TABLES")
        tables = [row[0] for row in cursor.fetchall()]
        return {
            "status": "success",
            "message": "Connected to MySQL/MariaDB successfully!",
            "database": database_name,
            "tables": tables,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {exc}")
    finally:
        cursor.close()

@router.get("/users")
def get_all_users(db=Depends(get_db)):
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, name, email, created_at FROM users ORDER BY id DESC")
        return cursor.fetchall()
    finally:
        cursor.close()
