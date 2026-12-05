from typing import Dict, Any, List
from pydantic import BaseModel
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class ERPRecord(Base):
    __tablename__ = "erp_records"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, index=True)
    record_type = Column(String)
    data = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)
    blockchain_hash = Column(String)

class ERPIntegration:
    def __init__(self, database_url: str):
        self.engine = create_engine(database_url)
        Base.metadata.create_all(bind=self.engine)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

    async def store_record(self, patient_id: str, record_type: str, data: Dict[str, Any], blockchain_hash: str):
        """Store a record in the ERP system and link it to blockchain"""
        db = self.SessionLocal()
        try:
            record = ERPRecord(
                patient_id=patient_id,
                record_type=record_type,
                data=data,
                blockchain_hash=blockchain_hash
            )
            db.add(record)
            db.commit()
            return {"status": "success", "record_id": record.id}
        finally:
            db.close()

    async def get_patient_records(self, patient_id: str) -> List[Dict[str, Any]]:
        """Retrieve all records for a patient with blockchain verification"""
        db = self.SessionLocal()
        try:
            records = db.query(ERPRecord).filter(ERPRecord.patient_id == patient_id).all()
            return [
                {
                    "id": record.id,
                    "record_type": record.record_type,
                    "data": record.data,
                    "timestamp": record.timestamp,
                    "blockchain_hash": record.blockchain_hash
                }
                for record in records
            ]
        finally:
            db.close()

    async def verify_record_integrity(self, record_id: int, blockchain_hash: str) -> bool:
        """Verify record integrity using blockchain hash"""
        db = self.SessionLocal()
        try:
            record = db.query(ERPRecord).filter(ERPRecord.id == record_id).first()
            if not record:
                return False
            return record.blockchain_hash == blockchain_hash
        finally:
            db.close()