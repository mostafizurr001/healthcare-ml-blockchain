from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from web3 import Web3
from dotenv import load_dotenv
import os
import sys
import numpy as np
from datetime import timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ml_models.model import MLModel
from backend.auth import (
    Token, User, create_access_token, get_current_user,
    check_permissions, ACCESS_TOKEN_EXPIRE_MINUTES
)
from backend.erp import ERPIntegration

app = FastAPI()
load_dotenv()

# Initialize components
w3 = Web3(Web3.HTTPProvider(os.getenv('ETHEREUM_NODE_URL')))
ml_model = MLModel()
erp = ERPIntegration(os.getenv('DATABASE_URL'))

class HealthData(BaseModel):
    patient_id: str
    data: dict
    record_type: str

@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    # TODO: Implement user verification against database
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": form_data.username, "role": "doctor"},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/")
async def root():
    return {"message": "Healthcare ML Blockchain API"}

@app.post("/health-data")
async def store_health_data(
    data: HealthData,
    current_user: User = Depends(check_permissions("doctor"))
):
    try:
        # Convert data to format suitable for ML model
        ml_input = np.array([list(data.data.values())])
        
        # Get predictions and blockchain hash
        ml_results = ml_model.predict(ml_input)
        
        # Store in ERP and blockchain
        erp_result = await erp.store_record(
            data.patient_id,
            data.record_type,
            {**data.data, "ml_prediction": ml_results["predictions"].tolist()},
            ml_results["data_hash"]
        )
        
        # Store hash in blockchain
        tx_hash = w3.eth.send_transaction({
            'to': os.getenv('CONTRACT_ADDRESS'),
            'data': ml_results["data_hash"].encode(),
        })
        
        return {
            "status": "success",
            "message": "Data stored successfully",
            "erp_record_id": erp_result["record_id"],
            "blockchain_tx": tx_hash.hex(),
            "ml_prediction": ml_results["predictions"].tolist()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health-data/{patient_id}")
async def get_health_data(
    patient_id: str,
    current_user: User = Depends(check_permissions("doctor"))
):
    try:
        # Retrieve records from ERP
        records = await erp.get_patient_records(patient_id)
        
        # Verify each record against blockchain
        verified_records = []
        for record in records:
            is_verified = await erp.verify_record_integrity(
                record["id"],
                record["blockchain_hash"]
            )
            verified_records.append({
                **record,
                "verified": is_verified
            })
            
        return {"status": "success", "data": verified_records}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))