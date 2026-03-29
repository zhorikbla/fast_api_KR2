from fastapi import FastAPI, Response, Cookie, HTTPException
from typing import Optional
import uuid

app = FastAPI(title="Task 5.1")

fake_user = {
    "username": "user123",
    "password": "password123"
}

sessions = {}


@app.post("/login")
async def login(response: Response, username: str, password: str):
    if username != fake_user["username"] or password != fake_user["password"]:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    session_token = str(uuid.uuid4())
    sessions[session_token] = username

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=300
    )

    return {"message": "Logged in"}


@app.get("/user")
async def get_user(session_token: Optional[str] = Cookie(default=None)):
    if not session_token or session_token not in sessions:
        raise HTTPException(status_code=401, detail="Unauthorized")

    return {"username": sessions[session_token]}