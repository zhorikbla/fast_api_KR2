from fastapi import FastAPI, Response, Cookie, HTTPException
from typing import Optional
import uuid
import time
from itsdangerous import TimestampSigner, BadSignature

app = FastAPI(title="Task 5.2")

SECRET_KEY = "super-secret-key"
signer = TimestampSigner(SECRET_KEY)

fake_user = {
    "username": "user123",
    "password": "password123"
}


@app.post("/login")
async def login(response: Response, username: str, password: str):
    if username != fake_user["username"] or password != fake_user["password"]:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_id = str(uuid.uuid4())
    timestamp = str(int(time.time()))

    raw = f"{user_id}.{timestamp}"
    signed = signer.sign(raw.encode()).decode()

    response.set_cookie(
        key="session_token",
        value=signed,
        httponly=True,
        max_age=300
    )

    return {"message": "Logged in (signed)"}


@app.get("/profile")
async def profile(session_token: Optional[str] = Cookie(default=None)):
    if not session_token:
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        data = signer.unsign(session_token, max_age=300).decode()
        user_id, timestamp = data.split(".")

        return {"user_id": user_id}

    except BadSignature:
        raise HTTPException(status_code=401, detail="Invalid session")