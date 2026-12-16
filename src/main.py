import csv
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from starlette.responses import FileResponse

#accounts : {email: password}
accounts = {}
app = FastAPI()

# player data
player = {}

@app.get("/player")
def get_player():
    #raise HTTPException(status_code=400, detail="Unknown Error")
    return player

@app.post("/player")
def save_player(player_data: dict):
    player.clear()
    player.update(player_data)
    return player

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
    return {"email": body.email}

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