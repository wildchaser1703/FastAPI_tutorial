from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import json

app = FastAPI()

class Patient(BaseModel):
    id : Annotated[str, Field(..., description = "ID of the member", examples = ["P001"])]
    name : Annotated[str, Field(..., description = "Name of the member", examples = ["Anita"])]
    city : Annotated[str, Field(..., description = "City of the member", examples = ["Bombay"])] 
    age : Annotated[int, Field(..., description = "Age of the member", examples = ["30"])]
    gender : Annotated[Literal["male", "female", "others"], Field(..., description = "Gender of the member")]
    height : Annotated[float, Field(..., description = "Height of the member", examples = [172.1])]
    weight : Annotated[float, Field(..., description = "Weight of the member", examples = [56.8])]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight / ((self.height / 100) ** 2), 1)
        return bmi

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal"
        else:
            return "Overweight"
        
class PatientUpdate(BaseModel):
    name : Annotated[Optional[str], Field(default= None)]
    city : Annotated[Optional[str], Field(default= None)] 
    age : Annotated[Optional[int], Field(default= None)]
    gender : Annotated[Optional[Literal["male", "female", "others"]], Field(default= None)]
    height : Annotated[Optional[float], Field(default= None)]
    weight : Annotated[Optional[float], Field(default= None)]


## Retrieve
def load_data():
    with open('data.json') as f:
        data = json.load(f)
    return data

def save_data(data):
        with open("data.json", "w") as f:
            json.dump(data, f)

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

@app.get("/patient/{patient_id}")
def view_member(patient_id: str):
    #load every member's data
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Member not found")

@app.get("/sort")
def sort_patient(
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

## Create
@app.post("/create")
def create_patient(patient: Patient):
    # load existing data
    data = load_data()

    # check if the patient already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient already exists")
    
    # add new patient to the database
    # Step 1: convert pydantic object to dict
    data[patient.id] = patient.model_dump(mode='json')

    #save into json file
    save_data(data)

    return JSONResponse(status_code=201, content="Member added")

## Update
# Create a new pydantic object here as patient object already has 
# all required fields
@app.put("/edit/{patient_id}")
def update_patient(patient_id: str, patient_update: PatientUpdate):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient ID not found")
    existing_patient_info = data[patient_id]
    
    ## Step 1: Convert pydantic object patient_update to a dict
    ## Step 2: Just convert user defined values to dict type 
    updated_patient_info = patient_update.model_dump(exclude_unset=True)

    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value

    ## Step 3: Now based on the new values of the pydantic object
    # update the fields such as bmi and verdict
    # eg. existing_patient_info -> pydantic object -> updated bmi + verdict
    existing_patient_info["id"] = patient_id
    patient_pydantic_obj = Patient(**existing_patient_info)
    # -> pydantic object -> dict
    existing_patient_info = patient_pydantic_obj.model_dump(exclude={"id"})
     
    ## add this dict to data
    data[patient_id] = existing_patient_info

    ## save data
    save_data(data)

    return JSONResponse(status_code=200, content={"message" : "Patient Updated"})

## Delete
@app.delete("/delete/{patient_id}")
def delete_patient(patient_id : str):

    #load_data
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200, content={"message" : "Patient deleted successfully"})
