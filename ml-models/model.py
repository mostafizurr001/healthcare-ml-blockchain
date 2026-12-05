import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
import torch
import torch.nn as nn
from typing import Dict, List, Any
import hashlib
import json

class HybridModel:
    def __init__(self):
        self.deep_model = None
        self.rf_model = None
        self.data_hash = None
        self.feature_importance = {}
        self.model_metrics = {}
        self.anomaly_detector = None
        
    def compute_hash(self, data: np.ndarray) -> str:
        """Compute hash of data for blockchain verification"""
        return hashlib.sha256(data.tobytes()).hexdigest()
        
    def detect_anomalies(self, data: np.ndarray) -> np.ndarray:
        """Detect anomalies in health data"""
        from sklearn.ensemble import IsolationForest
        if self.anomaly_detector is None:
            self.anomaly_detector = IsolationForest(contamination=0.1)
            self.anomaly_detector.fit(data)
        return self.anomaly_detector.predict(data)
    
    def compute_feature_importance(self, X: np.ndarray, feature_names: List[str]):
        """Compute and store feature importance"""
        if self.rf_model is not None:
            importances = self.rf_model.feature_importances_
            self.feature_importance = dict(zip(feature_names, importances))
            
    def evaluate_model(self, X: np.ndarray, y: np.ndarray):
        """Evaluate model performance"""
        from sklearn.metrics import roc_auc_score, precision_score, recall_score
        
        # Deep model evaluation
        X_tensor = torch.FloatTensor(X)
        with torch.no_grad():
            deep_preds = self.deep_model(X_tensor).numpy()
        
        # RF model evaluation
        rf_preds = self.rf_model.predict_proba(X)[:, 1]
        
        # Ensemble predictions
        final_preds = (deep_preds + rf_preds.reshape(-1, 1)) / 2
        
        # Store metrics
        self.model_metrics = {
            "auc_score": roc_auc_score(y, final_preds),
            "precision": precision_score(y, final_preds > 0.5),
            "recall": recall_score(y, final_preds > 0.5)
        }

class HealthcarePredictor(nn.Module):
    def __init__(self, input_size):
        super(HealthcarePredictor, self).__init__()
        self.layer1 = nn.Linear(input_size, 64)
        self.layer2 = nn.Linear(64, 32)
        self.layer3 = nn.Linear(32, 1)
        self.relu = nn.ReLU()
        
    def forward(self, x):
        x = self.relu(self.layer1(x))
        x = self.relu(self.layer2(x))
        x = torch.sigmoid(self.layer3(x))
        return x

class MLModel:
    def __init__(self):
        self.scaler = StandardScaler()
        self.hybrid_model = HybridModel()
        self.deep_model = HealthcarePredictor(input_size=64)
        self.rf_model = RandomForestClassifier(n_estimators=100)
        
    def preprocess_data(self, data: np.ndarray) -> tuple:
        """Preprocess data and compute blockchain hash"""
        scaled_data = self.scaler.fit_transform(data)
        data_hash = self.hybrid_model.compute_hash(scaled_data)
        return scaled_data, data_hash
        
    def train(self, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """Train hybrid model and store results on blockchain"""
        X_scaled, data_hash = self.preprocess_data(X)
        
        # Train deep learning model
        X_tensor = torch.FloatTensor(X_scaled)
        y_tensor = torch.FloatTensor(y)
        self.deep_model.train()
        optimizer = torch.optim.Adam(self.deep_model.parameters())
        criterion = nn.BCELoss()
        
        for epoch in range(100):
            optimizer.zero_grad()
            outputs = self.deep_model(X_tensor)
            loss = criterion(outputs.squeeze(), y_tensor)
            loss.backward()
            optimizer.step()
            
        # Train random forest
        self.rf_model.fit(X_scaled, y)
        
        return {
            "data_hash": data_hash,
            "deep_model_state": self.deep_model.state_dict(),
            "rf_model_params": self.rf_model.get_params()
        }
        
    def predict(self, X: np.ndarray) -> Dict[str, Any]:
        """Make predictions using hybrid model"""
        X_scaled, data_hash = self.preprocess_data(X)
        
        # Deep learning prediction
        X_tensor = torch.FloatTensor(X_scaled)
        self.deep_model.eval()
        with torch.no_grad():
            deep_preds = self.deep_model(X_tensor).numpy()
            
        # Random forest prediction
        rf_preds = self.rf_model.predict_proba(X_scaled)
        
        # Ensemble predictions
        final_preds = (deep_preds + rf_preds[:, 1].reshape(-1, 1)) / 2
        
        return {
            "predictions": final_preds,
            "data_hash": data_hash,
            "model_version": "1.0"
        }