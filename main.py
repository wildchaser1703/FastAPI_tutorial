from fastapi import FastAPI, Path, HTTPException, Query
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
    raise HTTPException(status_code=404, detail="Member not found")

@app.get("/sort")
def sort_members(
    sort_by: str = Query(..., description="Sort on the basis of age, city"),
    order: str = Query('asc', description="sort in ascending or descending order")
):
    valid_fields = ["age", "city","gender"]
    sort_order = ["asc", "desc"]

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid field, select value from {valid_fields}")
    
    if order not in sort_order:
        raise HTTPException(status_code=400, detail=f"Invalid sorting order, select valid order from {sort_order}")
    
    data = load_data()

    reverse_sort = True if order == "desc" else False

    sorted_data = sorted(
        data.values(),
        key=lambda x: x.get(sort_by, 0),
        reverse=reverse_sort
    )
    return sorted_data
