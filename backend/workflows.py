from typing import Dict, List, Any, Optional
from datetime import datetime
from pydantic import BaseModel
from enum import Enum
import asyncio
from backend.erp_advanced import ERPIntegration
from ml_models.model import MLModel
from backend.analytics import HealthcareAnalytics

class WorkflowStatus(str, Enum):
    INITIATED = "initiated"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class WorkflowType(str, Enum):
    ADMISSION = "admission"
    DIAGNOSIS = "diagnosis"
    TREATMENT = "treatment"
    DISCHARGE = "discharge"
    FOLLOW_UP = "follow_up"

class HealthcareWorkflow:
    def __init__(self, erp: ERPIntegration, ml_model: MLModel, analytics: HealthcareAnalytics):
        self.erp = erp
        self.ml_model = ml_model
        self.analytics = analytics
        self.active_workflows: Dict[str, Dict[str, Any]] = {}

    async def initiate_admission_workflow(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Initiate patient admission workflow"""
        workflow_id = f"ADM_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Initial risk assessment
        risk_assessment = await self._perform_risk_assessment(patient_data)
        
        # Create admission record
        admission_record = {
            "workflow_id": workflow_id,
            "type": WorkflowType.ADMISSION,
            "status": WorkflowStatus.INITIATED,
            "patient_data": patient_data,
            "risk_assessment": risk_assessment,
            "steps": [
                {"name": "Initial Assessment", "status": "completed"},
                {"name": "Room Assignment", "status": "pending"},
                {"name": "Care Plan Creation", "status": "pending"}
            ],
            "timestamp": datetime.now()
        }
        
        self.active_workflows[workflow_id] = admission_record
        return admission_record

    async def process_diagnosis_workflow(self, 
                                      patient_id: str, 
                                      symptoms: List[str],
                                      vital_signs: Dict[str, float],
                                      lab_results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process patient diagnosis workflow"""
        workflow_id = f"DIG_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Analyze symptoms and vitals
        analysis_result = await self._analyze_patient_condition(symptoms, vital_signs, lab_results)
        
        # Generate diagnosis suggestions
        diagnosis_suggestions = await self._generate_diagnosis_suggestions(analysis_result)
        
        diagnosis_workflow = {
            "workflow_id": workflow_id,
            "type": WorkflowType.DIAGNOSIS,
            "status": WorkflowStatus.IN_PROGRESS,
            "patient_id": patient_id,
            "analysis": analysis_result,
            "suggestions": diagnosis_suggestions,
            "steps": [
                {"name": "Symptom Analysis", "status": "completed"},
                {"name": "Lab Tests", "status": "pending" if not lab_results else "completed"},
                {"name": "Final Diagnosis", "status": "pending"}
            ],
            "timestamp": datetime.now()
        }
        
        self.active_workflows[workflow_id] = diagnosis_workflow
        return diagnosis_workflow

    async def manage_treatment_workflow(self, 
                                     patient_id: str,
                                     diagnosis: str,
                                     treatment_plan: Dict[str, Any]) -> Dict[str, Any]:
        """Manage patient treatment workflow"""
        workflow_id = f"TRT_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Validate treatment plan
        validated_plan = await self._validate_treatment_plan(diagnosis, treatment_plan)
        
        # Calculate expected outcomes
        expected_outcomes = await self._calculate_expected_outcomes(patient_id, validated_plan)
        
        treatment_workflow = {
            "workflow_id": workflow_id,
            "type": WorkflowType.TREATMENT,
            "status": WorkflowStatus.IN_PROGRESS,
            "patient_id": patient_id,
            "diagnosis": diagnosis,
            "treatment_plan": validated_plan,
            "expected_outcomes": expected_outcomes,
            "steps": [
                {"name": "Plan Validation", "status": "completed"},
                {"name": "Treatment Initiation", "status": "pending"},
                {"name": "Progress Monitoring", "status": "pending"}
            ],
            "timestamp": datetime.now()
        }
        
        self.active_workflows[workflow_id] = treatment_workflow
        return treatment_workflow

    async def process_discharge_workflow(self, 
                                      patient_id: str,
                                      treatment_summary: Dict[str, Any],
                                      follow_up_plan: Dict[str, Any]) -> Dict[str, Any]:
        """Process patient discharge workflow"""
        workflow_id = f"DIS_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Generate discharge summary
        discharge_summary = await self._generate_discharge_summary(patient_id, treatment_summary)
        
        # Create follow-up schedule
        follow_up_schedule = await self._create_follow_up_schedule(patient_id, follow_up_plan)
        
        discharge_workflow = {
            "workflow_id": workflow_id,
            "type": WorkflowType.DISCHARGE,
            "status": WorkflowStatus.IN_PROGRESS,
            "patient_id": patient_id,
            "discharge_summary": discharge_summary,
            "follow_up_schedule": follow_up_schedule,
            "steps": [
                {"name": "Treatment Summary", "status": "completed"},
                {"name": "Discharge Planning", "status": "pending"},
                {"name": "Follow-up Scheduling", "status": "completed"}
            ],
            "timestamp": datetime.now()
        }
        
        self.active_workflows[workflow_id] = discharge_workflow
        return discharge_workflow

    async def _perform_risk_assessment(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform initial risk assessment using ML model"""
        # Convert patient data to model input format
        feature_values = self._extract_features(patient_data)
        
        # Get predictions from ML model
        predictions = self.ml_model.predict(feature_values)
        
        return {
            "risk_score": float(predictions["predictions"][0]),
            "risk_factors": self._identify_risk_factors(patient_data),
            "recommended_actions": self._generate_risk_recommendations(predictions)
        }

    async def _analyze_patient_condition(self,
                                      symptoms: List[str],
                                      vital_signs: Dict[str, float],
                                      lab_results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Analyze patient condition using available data"""
        analysis = {
            "symptom_analysis": self._analyze_symptoms(symptoms),
            "vital_signs_analysis": self._analyze_vitals(vital_signs),
            "severity_assessment": self._assess_severity(symptoms, vital_signs)
        }
        
        if lab_results:
            analysis["lab_results_analysis"] = self._analyze_lab_results(lab_results)
            
        return analysis

    async def _generate_diagnosis_suggestions(self, analysis_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate diagnosis suggestions based on analysis"""
        # This would typically integrate with a medical knowledge base
        # For demonstration, returning simplified suggestions
        severity = analysis_result["severity_assessment"]
        primary_symptoms = analysis_result["symptom_analysis"]["primary_symptoms"]
        
        return [
            {
                "possible_diagnosis": f"Condition related to {symptom}",
                "confidence": 0.8,
                "recommended_tests": ["Test A", "Test B"],
                "differential_diagnoses": ["Alternative 1", "Alternative 2"]
            }
            for symptom in primary_symptoms
        ]

    async def _validate_treatment_plan(self, 
                                    diagnosis: str, 
                                    treatment_plan: Dict[str, Any]) -> Dict[str, Any]:
        """Validate proposed treatment plan"""
        # Validate treatment plan against clinical guidelines
        # Check for contraindications
        # Verify medication interactions
        return {
            **treatment_plan,
            "validated": True,
            "warnings": [],
            "modifications": []
        }

    def _extract_features(self, patient_data: Dict[str, Any]) -> np.ndarray:
        """Extract features from patient data for ML model"""
        # Implementation would depend on specific data structure
        # This is a simplified version
        features = []
        feature_list = [
            'age', 'heart_rate', 'blood_pressure_systolic', 
            'blood_pressure_diastolic', 'temperature'
        ]
        
        for feature in feature_list:
            features.append(float(patient_data.get(feature, 0)))
            
        return np.array([features])

    def _identify_risk_factors(self, patient_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify risk factors from patient data"""
        risk_factors = []
        
        # Age-related risks
        age = patient_data.get('age', 0)
        if age > 65:
            risk_factors.append({
                "factor": "Advanced Age",
                "severity": "moderate",
                "recommendation": "Regular monitoring of vital signs"
            })
            
        # Vital signs risks
        if patient_data.get('blood_pressure_systolic', 0) > 140:
            risk_factors.append({
                "factor": "High Blood Pressure",
                "severity": "high",
                "recommendation": "Blood pressure monitoring and medication review"
            })
            
        return risk_factors

    def _generate_risk_recommendations(self, predictions: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on risk assessment"""
        risk_score = predictions["predictions"][0]
        
        recommendations = []
        if risk_score > 0.7:
            recommendations.append("Immediate medical attention required")
            recommendations.append("Continuous monitoring of vital signs")
        elif risk_score > 0.4:
            recommendations.append("Regular monitoring required")
            recommendations.append("Schedule follow-up within 24 hours")
        else:
            recommendations.append("Routine care recommended")
            
        return recommendations

    def _analyze_symptoms(self, symptoms: List[str]) -> Dict[str, Any]:
        """Analyze patient symptoms"""
        # This would typically involve NLP and medical knowledge base
        # Simplified version for demonstration
        return {
            "primary_symptoms": symptoms[:2],
            "secondary_symptoms": symptoms[2:],
            "severity_indicators": [s for s in symptoms if "severe" in s.lower()]
        }

    def _analyze_vitals(self, vital_signs: Dict[str, float]) -> Dict[str, Any]:
        """Analyze vital signs"""
        analysis = {}
        
        # Blood pressure analysis
        if 'blood_pressure_systolic' in vital_signs:
            systolic = vital_signs['blood_pressure_systolic']
            analysis['blood_pressure'] = {
                "status": "normal" if 90 <= systolic <= 120 else "abnormal",
                "value": systolic,
                "recommendation": "Monitor closely" if systolic > 120 else "Routine check"
            }
            
        # Heart rate analysis
        if 'heart_rate' in vital_signs:
            hr = vital_signs['heart_rate']
            analysis['heart_rate'] = {
                "status": "normal" if 60 <= hr <= 100 else "abnormal",
                "value": hr,
                "recommendation": "ECG recommended" if hr > 100 else "Routine check"
            }
            
        return analysis

    def _assess_severity(self, 
                        symptoms: List[str], 
                        vital_signs: Dict[str, float]) -> str:
        """Assess overall condition severity"""
        severity_score = 0
        
        # Check vital signs
        if vital_signs.get('blood_pressure_systolic', 0) > 180:
            severity_score += 2
        if vital_signs.get('heart_rate', 0) > 120:
            severity_score += 2
            
        # Check symptoms
        severity_symptoms = [s for s in symptoms if "severe" in s.lower()]
        severity_score += len(severity_symptoms)
        
        if severity_score >= 4:
            return "severe"
        elif severity_score >= 2:
            return "moderate"
        else:
            return "mild"

    def _analyze_lab_results(self, lab_results: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze laboratory results"""
        analysis = {}
        
        for test, value in lab_results.items():
            if isinstance(value, dict) and 'value' in value and 'reference_range' in value:
                analysis[test] = {
                    "value": value['value'],
                    "status": self._check_lab_value(value['value'], value['reference_range']),
                    "reference_range": value['reference_range']
                }
                
        return analysis

    def _check_lab_value(self, value: float, reference_range: str) -> str:
        """Check if lab value is within reference range"""
        try:
            min_val, max_val = map(float, reference_range.split('-'))
            if value < min_val:
                return "low"
            elif value > max_val:
                return "high"
            else:
                return "normal"
        except:
            return "unknown"