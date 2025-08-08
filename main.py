from fastapi import FastAPI, Path
import json

app = FastAPI()

def load_data():
    with open('data.json') as f:
        data = json.load(f)
    return data

@app.get("/")
def hello():
    return {"message": "Membership Details API"}

@app.get("/about")
def about():
    return {"message": "A fully functional API to manage data"}

@app.get("/view")
def view():
    data = load_data()
    return data

@app.get("/member/{member_id}")
def view_member(member_id: str):
    #load every member's data
    data = load_data()
    if member_id in data:
        return data[member_id]
    return {"message" : "Member not found"}

