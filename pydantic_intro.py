from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator, computed_field
from typing import List, Dict, Optional, Annotated


class Address(BaseModel):
    street_number: str
    city: str
    state: str

class Patient(BaseModel):
    name: Annotated[str, Field(max_length=50, title="Name of Patient", description="The name of the patient", example="John Doe")]
    email: EmailStr = Field(description="The email address of the patient", example="johndoe@example.com")
    address: Address
    age: int = Field(gt = 10, lt = 120, description="The age of the patient", example=30)
    height: float = Annotated[Field(gt = 0, strict=True)]
    weight: float = Annotated[Field(gt = 0, strict=True)]
    married: Annotated[bool, Field(default=None, description="Marital status of the patient")]
    allergies: Annotated[List[str], Field(default=None, max_length=5)]
    contact_details: Optional[Dict[str, str]] = None
    
    @field_validator("email")
    @classmethod
    def email_validator(cls, value):
        
        valid_domains = ['hdfc.com', 'icici.com']
        domain_name = value.split('@')[-1]
        
        if domain_name not in valid_domains:
            raise ValueError(f'Invalid domain name {domain_name}')
        return value
    
    @model_validator(mode='after')
    def validate_emergency_contact(cls, model):
        if model.age>60 and 'emergency' not in model.contact_details:
            raise ValueError('Emergency contact details are required for patients over 60 years old')
        return model
    
    @computed_field
    @property
    def calculate_bmi(self) -> float:
        return self.weight / (self.height ** 2)

def insert_data(patient: Patient):
    print(patient.name)
    print(patient.age)
    print("inserted data successfully")

patient_info = Patient(name="John Doe", age=30)

# Convert model to dict before using ** unpacking
patient1 = Patient(**patient_info)

insert_data(patient1)