import csv
import os

import secrets
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from starlette.responses import FileResponse

#accounts : {email: password}
accounts = {}
app = FastAPI()

# Read 「Authorization: Bearer Token」at request header
bearer_scheme = HTTPBearer(auto_error=False)

# detect whose request by token
def get_current_user(credentials=Depends(bearer_scheme)):
    # credentials: certification information that read from header. If no token was sent, it is None
    # credentials.credentials: Token Characters in it

    # If no token is provided or if the token is not one that we issued, return a 401 status code
    if credentials is None or credentials.credentials not in tokens:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    return {"email": tokens[credentials.credentials]}

# player data
players = {}

#token
tokens = {}

@app.get("/player")
def get_player(user=Depends(get_current_user)):
    return players.get(user["email"], {})

@app.post("/player")
def save_player(player_data: dict, user=Depends(get_current_user)):
    players[user["email"]] = player_data
    return player_data

## register or login request post data
class AccountRequest(BaseModel):
    email: str
    password: str

#GET /auto/register?email=lim@dev.com&password=123qwe123
@app.post("/auth/register")
def register(body: AccountRequest):
    # If it is duplicated account then return error code 400 and reason
    if body.email in accounts:
        raise HTTPException(status_code=400, detail="Email already registered")
    accounts[body.email] = body.password
    return {"result": True}

@app.post("/auth/login")
def login(body: AccountRequest):
    # if none account or incorrect password, return 401 error code
    if accounts.get(body.email) != body.password:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    # make token by using characters that are difficult to predict, and record whose
    token = secrets.token_hex(16)
    tokens[token] = body.email
    return {"email": body.email, "access_token": token}

@app.get("/tables/attendance_reward")
def attendance():
    rewards = []
    with open("tables/AttendanceRewardTablee.csv") as csvfile:
        for row in csv.DictReader(csvfile):
            rewards.append({
                "day": int(row["day"]),
                "type": row["type"],
                "amount": int(row["amount"]),
            })
    return {"rewards": rewards}