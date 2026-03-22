from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Optional, Literal
import json

app = FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description="The ID of the patient", example="P001")]
    name: Annotated[str, Field(..., description="The name of the patient", example="John Doe")]
    city: Annotated[str, Field(..., description="The city of the patient", example="New York")]
    age: Annotated[int, Field(..., gt=0, lt=120, description="The age of the patient", example=30)]
    gender: Annotated[str, Field(..., description="The gender of the patient", example="Male")]
    height: Annotated[float, Field(..., gt=0, description="The height of the patient", example=175.5)]
    weight: Annotated[float, Field(..., gt=0, description="The weight of the patient", example=70.0)]
    
    @computed_field
    @property
    def bmi(self) -> float:
        return self.weight / (self.height / 100) ** 2
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi > 30:
            return "Overweight"
        elif self.bmi < 18.5:
            return "Underweight"
        else:
            return "Normal weight"
        
class UpdatedPatient(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0, lt=120)]
    gender: Annotated[Optional[Literal["Male", "Female"]], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]



def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data

def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f)

@app.get("/")
def hello():
    return({"message": " Patient Management system API"})

@app.get("/about")
def about():
    return({"message": "A fully functional API to manage patients, doctors, and appointments in a healthcare system."})

@app.get("/view")
def view():
    data = load_data()

    return data 

@app.get("/patient/{patient_id}")
def view_patient(patient_id: str = Path(..., description="The ID of the patient to retrieve", example="P001")):
    #load all the patients
    data = load_data()

    if patient_id in data:
        return {"message": data[patient_id]}
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get("/sort")
def sort_patients(sort_by: str = Query( ..., description="The field to sort the patients by", example="name"), order: str = Query("asc", description="The order to sort the patients (asc or desc)", example="asc")):
    
    valid_fields = ['height', 'weight', 'bmi']

    if(sort_by not in valid_fields):
        raise HTTPException(status_code=400, detail=f'Invalid fields selected from {valid_fields}')
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='Invalid order selected, choose either "asc" or "desc"')
    
    data = load_data()

    sort_order = True if order == 'desc' else False

    sorted_data = sorted(data.values(), key=lambda x: x[sort_by], reverse=sort_order)

    return sorted_data

@app.post("/create")
def create_patient(patient: Patient):
    
    #load existing data
    existing_data = load_data()
    # check if the patient already exists
    if patient.id in existing_data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")
    # new patient add to the db
    existing_data[patient.id] = patient.model_dump(exclude=['id'])
    # save the new patient data to the db
    save_data(existing_data) 
    
    return JSONResponse(content={"message": "Patient created successfully"}, status_code=201)

@app.put("/edit/{patient_id}")
def patient_update(patient_id: str, patient_update: UpdatedPatient):
    
    data = load_data()
    
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    existing_patient_info = data[patient_id]
    
    updated_patient_info = patient_update.model_dump(exclude_unset=True)
    
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value
    
    existing_patient_info['id'] = patient_id
    patient_pydantic_object = Patient(**existing_patient_info)
    data[patient_id] = patient_pydantic_object.model_dump(exclude={'id'})
    
    save_data(data)
    
    return JSONResponse(content={"message": "Patient updated successfully"}, status_code=200)


@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str):
    data = load_data()
    
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    del data[patient_id]
    save_data(data)
    
    return JSONResponse(content={"message": "Patient deleted successfully"}, status_code=200)