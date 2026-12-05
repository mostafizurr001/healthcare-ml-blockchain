from pydantic import BaseModel, validator, Field
from typing import List, Dict, Optional, Union
from datetime import datetime
import re

class VitalSigns(BaseModel):
    blood_pressure_systolic: int = Field(..., ge=60, le=250)
    blood_pressure_diastolic: int = Field(..., ge=40, le=180)
    heart_rate: int = Field(..., ge=30, le=200)
    respiratory_rate: int = Field(..., ge=8, le=60)
    temperature: float = Field(..., ge=35.0, le=43.0)
    oxygen_saturation: int = Field(..., ge=60, le=100)

    @validator('blood_pressure_systolic')
    def validate_systolic(cls, v, values):
        if 'blood_pressure_diastolic' in values and v <= values['blood_pressure_diastolic']:
            raise ValueError('Systolic pressure must be greater than diastolic pressure')
        return v

class LabResults(BaseModel):
    test_name: str
    value: Union[float, int, str]
    unit: str
    reference_range: str
    timestamp: datetime
    lab_id: str = Field(..., regex=r'^LAB\d{6}$')

class Medication(BaseModel):
    name: str
    dosage: str
    frequency: str
    start_date: datetime
    end_date: Optional[datetime]
    prescriber_id: str = Field(..., regex=r'^DOC\d{6}$')
    
    @validator('end_date')
    def validate_dates(cls, v, values):
        if v and 'start_date' in values and v < values['start_date']:
            raise ValueError('End date must be after start date')
        return v

class Diagnosis(BaseModel):
    icd_code: str = Field(..., regex=r'^[A-Z]\d{2}(\.\d{1,2})?$')
    description: str
    severity: str = Field(..., regex=r'^(Mild|Moderate|Severe)$')
    diagnosed_date: datetime
    diagnosing_doctor: str = Field(..., regex=r'^DOC\d{6}$')
    status: str = Field(..., regex=r'^(Active|Resolved|Chronic)$')

class PatientDemographics(BaseModel):
    patient_id: str = Field(..., regex=r'^PAT\d{8}$')
    age: int = Field(..., ge=0, le=120)
    gender: str = Field(..., regex=r'^(Male|Female|Other)$')
    blood_type: str = Field(..., regex=r'^(A|B|AB|O)[+-]$')
    height: float = Field(..., ge=30, le=250)  # cm
    weight: float = Field(..., ge=0.5, le=500)  # kg
    ethnicity: str
    insurance_id: str

class HealthRecord(BaseModel):
    record_id: str = Field(..., regex=r'^REC\d{10}$')
    patient_demographics: PatientDemographics
    vital_signs: List[VitalSigns]
    lab_results: List[LabResults]
    medications: List[Medication]
    diagnoses: List[Diagnosis]
    timestamp: datetime
    facility_id: str = Field(..., regex=r'^FAC\d{4}$')
    
    class Config:
        schema_extra = {
            "example": {
                "record_id": "REC0123456789",
                "patient_demographics": {
                    "patient_id": "PAT12345678",
                    "age": 45,
                    "gender": "Female",
                    "blood_type": "O+",
                    "height": 165.5,
                    "weight": 70.2,
                    "ethnicity": "Caucasian",
                    "insurance_id": "INS123456"
                },
                "vital_signs": [{
                    "blood_pressure_systolic": 120,
                    "blood_pressure_diastolic": 80,
                    "heart_rate": 72,
                    "respiratory_rate": 16,
                    "temperature": 37.0,
                    "oxygen_saturation": 98
                }],
                "lab_results": [],
                "medications": [],
                "diagnoses": [],
                "timestamp": "2025-10-31T12:00:00",
                "facility_id": "FAC1234"
            }
        }