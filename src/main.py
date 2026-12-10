from fastapi import FastAPI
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