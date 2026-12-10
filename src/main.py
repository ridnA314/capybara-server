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

@app.get("/tables/attendance")
def attendance():
    return FileResponse("tables/AttendanceRewardTablee.csv", media_type="text/csv")