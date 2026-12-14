import csv
import os

from fastapi import FastAPI, HTTPException
from starlette.responses import FileResponse

app = FastAPI()

@app.get("/")
def root():
    return "This is capybara server"

@app.get("/hello")
def hello():
    return {'message': 'Hello! My name is Lim Chan'}

@app.get("/image/seal")
def seal():
    return FileResponse("images/seal.jpg")

@app.get("/image/{name}")
def image(name : str):
    if os.path.exists("images/" + name + ".png"):
        return FileResponse(f"images/{name}.png")
    else:
        raise HTTPException(status_code=404, detail="Image not found")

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

@app.get("/calculate/add")
def add(number1 : int, number2 : int, number3 : int = 0):
    return {'result' : (number1 + number2 + number3)}

@app.get("/calculate/sub")
def sub(number1 : int, number2 : int):
    return {'result' : (number1 - number2)}

@app.get("/calculate/mul")
def mul(number1 : int, number2 : int):
    return {'result' : (number1 * number2)}

@app.get("/calculate/div")
def div(number1 : int, number2 : int):
    if(number2 == 0):
        raise HTTPException(status_code=400, detail="Division by zero")
    return {'result' : (number1 / number2)}