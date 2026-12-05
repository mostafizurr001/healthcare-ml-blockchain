# Healthcare ML Blockchain (unfinished prototype)

An early-stage sketch of a healthcare data system that combines a FastAPI backend, an
ML model, a SQL "ERP" store and an Ethereum contract that is meant to hold record hashes.

## Status: prototype, not runnable end to end

This repository is published as-is, as unfinished work. Nothing here has been deployed, and no
accuracy, security or performance results exist. What I checked when preparing it for GitHub:

- All Python files compile (`py_compile`). The `ml-models/model.py` module trains and predicts
  on synthetic random data with 64 features (checked locally; this only shows the code path runs,
  not that the model is useful).
- `ml-models/model.py`: `predict()` fails with `NotFittedError` unless `train()` was called
  first, and there is no code to save or load trained weights. `predict()` also re-fits the
  `StandardScaler` on whatever it is given, and the network expects exactly 64 input features.
- `backend/main.py` imports `ml_models.model`, but the folder is named `ml-models`
  (hyphen), so the import fails until the folder is renamed or the path is changed.
- `POST /token` does not check credentials (there is a `TODO`); it issues a "doctor" token for any
  username. `backend/auth_enhanced.py` returns a mock user and is not wired into `main.py`.
  `SECRET_KEY` falls back to a placeholder string when the env variable is unset.
- The Solidity contract (`smart-contracts/HealthcareData.sol`) exposes `storeHealthData` /
  `getHealthData`. `backend/blockchain.py` expects a different contract interface
  (`storeHealthRecord` / `verifyHealthRecord`), and `main.py` sends a raw transaction instead.
  The contract has no access control, no tests, and has never been compiled or deployed here.
  Storing health data directly on a public chain would also be inappropriate; the intended design
  is to store hashes only.
- `frontend/` was an empty directory and is not included. A second contract file
  (`HealthcareDataRegistry.sol`) was empty and was left out.
- The earlier README claim that "all sensitive data is encrypted before storage" is **not
  implemented**: no encryption code exists in the backend. It has been removed.
- No tests are included. Pinned dependency versions in `requirements.txt` (2021 era) were not
  re-tested.

Do not use this with real patient data.

## Layout

```
backend/          FastAPI app, auth, ERP (SQLAlchemy) store, analytics, workflow and visualization helpers
ml-models/        Hybrid model: small PyTorch MLP + RandomForest ensemble, IsolationForest anomaly detector
smart-contracts/  HealthcareData.sol (minimal Solidity contract)
requirements.txt  Python dependencies (pinned, unverified)
```

## Configuration

Create a `.env` (never commit it) with `ETHEREUM_NODE_URL`, `CONTRACT_ADDRESS`, `PRIVATE_KEY`,
`DATABASE_URL`, `SECRET_KEY`. Use a throwaway test-network key only.

## What it would take to finish

1. Fix the `ml_models` import path and add a real training/evaluation pipeline on a public,
   properly licensed dataset, with weights saved and loaded.
2. Implement credential checks against a user store and remove the default secret.
3. Align the contract and `blockchain.py`, add access control, compile, test and deploy on a testnet.
4. Add the missing frontend and an actual test suite.
