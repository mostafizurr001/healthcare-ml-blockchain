from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON, ForeignKey, Table, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import json

Base = declarative_base()

# Association tables
patient_doctor = Table('patient_doctor', Base.metadata,
    Column('patient_id', Integer, ForeignKey('patients.id')),
    Column('doctor_id', Integer, ForeignKey('doctors.id'))
)

class Patient(Base):
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, index=True)
    demographics = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    records = relationship("HealthRecord", back_populates="patient")
    doctors = relationship("Doctor", secondary=patient_doctor, back_populates="patients")

class Doctor(Base):
    __tablename__ = "doctors"
    
    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, index=True)
    name = Column(String)
    specialization = Column(String)
    license_number = Column(String, unique=True)
    
    patients = relationship("Patient", secondary=patient_doctor, back_populates="doctors")
    records = relationship("HealthRecord", back_populates="doctor")

class HealthRecord(Base):
    __tablename__ = "health_records"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    doctor_id = Column(Integer, ForeignKey("doctors.id"))
    record_type = Column(String)
    data = Column(JSON)
    ml_predictions = Column(JSON)
    blockchain_hash = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    patient = relationship("Patient", back_populates="records")
    doctor = relationship("Doctor", back_populates="records")

class Billing(Base):
    __tablename__ = "billing"
    
    id = Column(Integer, primary_key=True, index=True)
    record_id = Column(Integer, ForeignKey("health_records.id"))
    amount = Column(Float)
    insurance_claim_id = Column(String)
    status = Column(String)  # pending, processed, denied
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)

class ERPIntegration:
    def __init__(self, database_url: str):
        self.engine = create_engine(database_url)
        Base.metadata.create_all(bind=self.engine)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

    async def create_patient(self, external_id: str, demographics: Dict[str, Any]):
        """Create a new patient record"""
        db = self.SessionLocal()
        try:
            patient = Patient(external_id=external_id, demographics=demographics)
            db.add(patient)
            db.commit()
            db.refresh(patient)
            return patient.id
        finally:
            db.close()

    async def assign_doctor(self, patient_id: str, doctor_id: str):
        """Assign a doctor to a patient"""
        db = self.SessionLocal()
        try:
            patient = db.query(Patient).filter(Patient.external_id == patient_id).first()
            doctor = db.query(Doctor).filter(Doctor.external_id == doctor_id).first()
            if patient and doctor:
                patient.doctors.append(doctor)
                db.commit()
                return True
            return False
        finally:
            db.close()

    async def create_health_record(self, patient_id: str, doctor_id: str, record_type: str, 
                                 data: Dict[str, Any], ml_predictions: Dict[str, Any], 
                                 blockchain_hash: str):
        """Create a new health record with billing"""
        db = self.SessionLocal()
        try:
            patient = db.query(Patient).filter(Patient.external_id == patient_id).first()
            doctor = db.query(Doctor).filter(Doctor.external_id == doctor_id).first()
            
            if not patient or not doctor:
                raise ValueError("Patient or Doctor not found")
            
            record = HealthRecord(
                patient_id=patient.id,
                doctor_id=doctor.id,
                record_type=record_type,
                data=data,
                ml_predictions=ml_predictions,
                blockchain_hash=blockchain_hash
            )
            db.add(record)
            
            # Create billing record
            billing = Billing(
                record_id=record.id,
                amount=self._calculate_billing_amount(record_type),
                status="pending"
            )
            db.add(billing)
            
            db.commit()
            return {"record_id": record.id, "billing_id": billing.id}
        finally:
            db.close()

    def _calculate_billing_amount(self, record_type: str) -> float:
        """Calculate billing amount based on record type"""
        billing_rates = {
            "consultation": 100.0,
            "lab_test": 150.0,
            "procedure": 500.0,
            "follow_up": 75.0
        }
        return billing_rates.get(record_type, 100.0)

    async def get_patient_history(self, patient_id: str) -> Dict[str, Any]:
        """Get complete patient history including records and billing"""
        db = self.SessionLocal()
        try:
            patient = db.query(Patient).filter(Patient.external_id == patient_id).first()
            if not patient:
                return None
                
            records = []
            for record in patient.records:
                billing = db.query(Billing).filter(Billing.record_id == record.id).first()
                records.append({
                    "id": record.id,
                    "type": record.record_type,
                    "data": record.data,
                    "ml_predictions": record.ml_predictions,
                    "timestamp": record.timestamp,
                    "blockchain_hash": record.blockchain_hash,
                    "billing": {
                        "amount": billing.amount if billing else None,
                        "status": billing.status if billing else None
                    }
                })
            
            return {
                "patient": {
                    "id": patient.external_id,
                    "demographics": patient.demographics
                },
                "doctors": [{"id": d.external_id, "name": d.name} for d in patient.doctors],
                "records": records
            }
        finally:
            db.close()

    async def process_insurance_claim(self, billing_id: int, insurance_claim_id: str):
        """Process insurance claim for a billing record"""
        db = self.SessionLocal()
        try:
            billing = db.query(Billing).filter(Billing.id == billing_id).first()
            if billing:
                billing.insurance_claim_id = insurance_claim_id
                billing.status = "processed"
                billing.processed_at = datetime.utcnow()
                db.commit()
                return True
            return False
        finally:
            db.close()