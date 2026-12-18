from supabase_auth.errors import AuthApiError, AuthInvalidJwtError
from src.core.supabase_client import make_supabase_client

import csv
import os
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from starlette.responses import FileResponse

app = FastAPI()

# Read 「Authorization: Bearer Token」at request header
bearer_scheme = HTTPBearer(auto_error=False)

# 토큰을 Supabase Auth에 보내 누가 보낸 요청인지 알아낸다
def get_current_user(credentials=Depends(bearer_scheme)):
    # 토큰을 안 보냈으면 401로 돌려준다
    if credentials is None:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    client = make_supabase_client()

    try:
        result = client.auth.get_user(credentials.credentials)
    except (AuthApiError, AuthInvalidJwtError):
        # 틀렸거나 만료된 토큰이다
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    return {"user_id": result.user.id, "email": result.user.email}

@app.get("/player")
def get_player(user=Depends(get_current_user)):
    client = make_supabase_client()

    result = (
        client.table("player_data")
        .select("data")
        .eq("user_id", user["user_id"])
        .execute()
    )

    # 아직 저장한 적이 없으면 빈 객체를 돌려준다
    if not result.data:
        return {}

    return result.data[0]["data"]


@app.post("/player")
def save_player(player_data: dict, user=Depends(get_current_user)):
    client = make_supabase_client()

    client.table("player_data").upsert(
        {
            "user_id": user["user_id"],
            "data": player_data,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        on_conflict="user_id",
    ).execute()

    return player_data

## register or login request post data
class AccountRequest(BaseModel):
    email: str
    password: str

#GET /auto/register?email=lim@dev.com&password=123qwe123
# POST /auth/register 요청이 오면 Supabase Auth에 가입시킨다
@app.post("/auth/register")
def register(body: AccountRequest):
    client = make_supabase_client()

    try:
        client.auth.sign_up({"email": body.email, "password": body.password})
    except AuthApiError as error:
        # 이미 있는 이메일이면 전처럼 400과 이유를 돌려준다
        if error.code == "user_already_exists":
            raise HTTPException(status_code=400, detail="이미 가입한 이메일입니다.")
        raise

    return {"result": True}

# POST /auth/login 요청이 오면 Supabase Auth에 로그인하고 이메일과 토큰을 돌려준다
@app.post("/auth/login")
def login(body: AccountRequest):
    client = make_supabase_client()

    try:
        result = client.auth.sign_in_with_password({"email": body.email, "password": body.password})
    except AuthApiError as error:
        # 없는 이메일이든 틀린 비밀번호든 같은 401로 돌려준다
        if error.code == "invalid_credentials":
            raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")
        raise

    return {"email": result.user.email, "access_token": result.session.access_token}

@app.get("/tables/attendance_reward")
def attendance_reward():
    client = make_supabase_client()

    result = (
        # nosql, linq(c#)
        client.table("attendance_rewards")
        .select("day,type,amount")
        .order("day")
        .execute()
    )

    return {"rewards": result.data}

@app.get("/tables/upgrade_spec")
def upgrade_spec():
    client = make_supabase_client()

    result = (
        client.table("upgrade_specs")
        .select("type,display_name,description_format,cost_currency_type,base_cost,cost_growth_rate,effect_per_level,max_level")
        .execute()
    )

    return {"specs": result.data}
