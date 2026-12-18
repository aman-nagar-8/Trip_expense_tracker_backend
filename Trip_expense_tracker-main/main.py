import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database.connection import connect_to_mysql, close_mysql_connection
from routes.auth import router as auth_router
from routes.testDB import router as test_db
from routes.trip import router as trip

@asynccontextmanager
async def lifespan(app: FastAPI):
    connect_to_mysql()
    yield
    close_mysql_connection()

app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)
app.include_router(test_db)
app.include_router(trip)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "Trip Expense Tracker API is running"}

@app.get("/health")
async def health():
    return {"message": "Server is running fine"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
