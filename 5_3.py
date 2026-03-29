from fastapi import FastAPI, Response, Cookie, HTTPException
from typing import Optional
import uuid
import time
from itsdangerous import TimestampSigner, BadSignature

app = FastAPI(title="Task 5.3")

SECRET_KEY = "super-secret-key"
signer = TimestampSigner(SECRET_KEY)

SESSION_LIFETIME = 300
REFRESH_THRESHOLD = 180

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
        max_age=SESSION_LIFETIME
    )

    return {"message": "Logged in"}


@app.get("/profile")
async def profile(response: Response, session_token: Optional[str] = Cookie(default=None)):
    if not session_token:
        raise HTTPException(status_code=401, detail="Session expired")

    try:
        data = signer.unsign(session_token, max_age=SESSION_LIFETIME).decode()
        user_id, last_activity = data.split(".")
        last_activity = int(last_activity)

        now = int(time.time())
        diff = now - last_activity

        if diff > SESSION_LIFETIME:
            raise HTTPException(status_code=401, detail="Session expired")

        # обновление сессии
        if REFRESH_THRESHOLD <= diff < SESSION_LIFETIME:
            new_raw = f"{user_id}.{now}"
            new_signed = signer.sign(new_raw.encode()).decode()

            response.set_cookie(
                key="session_token",
                value=new_signed,
                httponly=True,
                max_age=SESSION_LIFETIME
            )

        return {"user_id": user_id}

    except BadSignature:
        raise HTTPException(status_code=401, detail="Invalid session")