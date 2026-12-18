import os
import shutil
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, Request, status
from database.connection import get_db

router = APIRouter()
UPLOAD_DIR = "uploads/covers"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/new_trip", status_code=status.HTTP_201_CREATED)
async def create_new_trip(request: Request, db=Depends(get_db)):
    # Current frontend contract sends JSON. For image uploads, send a cover_url;
    # multipart file upload needs a separate Form/File endpoint.
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Request body must be valid JSON")

    start_date_value = data.get("start_date")
    if start_date_value:
        try:
            start_date_value = date.fromisoformat(str(start_date_value)[:10])
        except ValueError:
            raise HTTPException(status_code=400, detail="start_date must use YYYY-MM-DD format")

    user_id = data.get("user_id")
    user_email = data.get("user_email")
    friend_email = data.get("friend_email")
    cover_path = data.get("cover_url") or data.get("cover")

    cursor = db.cursor()
    try:
        cursor.execute(
            """INSERT INTO trips
               (start_date, cover, created_by_user_id, created_by_email, created_at)
               VALUES (%s, %s, %s, %s, %s)""",
            (start_date_value, cover_path, str(user_id) if user_id is not None else None,
             user_email, datetime.utcnow()),
        )
        trip_id = cursor.lastrowid

        members = []
        if user_email:
            members.append(user_email)
        if friend_email and friend_email not in members:
            members.append(friend_email)

        for email in members:
            cursor.execute(
                "INSERT INTO trip_members (trip_id, member_email) VALUES (%s, %s)",
                (trip_id, email),
            )
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        cursor.close()

    return {
        "message": "Trip created successfully",
        "trip_id": str(trip_id),
        "trip": {
            "id": str(trip_id),
            "start_date": start_date_value.isoformat() if start_date_value else None,
            "cover": cover_path,
            "members": members,
        },
        "success": True,
    }
