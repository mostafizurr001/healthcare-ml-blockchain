from typing import Dict, List, Any
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class HealthcareVisualization:
    def create_vital_signs_dashboard(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create interactive dashboard for vital signs"""
        vital_trends = data['vital_trends']
        
        # Create time series plots
        figures = {}
        
        # Heart rate trend
        if 'heart_rate' in vital_trends:
            fig_hr = go.Figure()
            fig_hr.add_trace(go.Scatter(
                y=vital_trends['heart_rate']['values'],
                mode='lines+markers',
                name='Heart Rate'
            ))
            fig_hr.update_layout(title='Heart Rate Trend')
            figures['heart_rate'] = fig_hr.to_json()
        
        # Blood pressure trend
        if 'blood_pressure' in vital_trends:
            fig_bp = go.Figure()
            fig_bp.add_trace(go.Scatter(
                y=vital_trends['blood_pressure']['blood_pressure_systolic'],
                mode='lines+markers',
                name='Systolic'
            ))
            fig_bp.add_trace(go.Scatter(
                y=vital_trends['blood_pressure']['blood_pressure_diastolic'],
                mode='lines+markers',
                name='Diastolic'
            ))
            fig_bp.update_layout(title='Blood Pressure Trend')
            figures['blood_pressure'] = fig_bp.to_json()
        
        return figures
    
    def create_risk_analysis_dashboard(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create dashboard for risk analysis"""
        figures = {}
        
        # Risk scatter plot
        scatter_data = data['scatter_plot']
        fig_scatter = px.scatter(
            x=scatter_data['x'],
            y=scatter_data['y'],
            color=scatter_data['risk_score'],
            title='Patient Risk Distribution'
        )
        figures['risk_scatter'] = fig_scatter.to_json()
        
        # Feature importance
        importance_data = data['feature_importance']
        fig_importance = go.Figure([go.Bar(
            x=list(importance_data.keys()),
            y=list(importance_data.values())
        )])
        fig_importance.update_layout(title='Feature Importance')
        figures['feature_importance'] = fig_importance.to_json()
        
        return figures
    
    def create_population_health_dashboard(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create population health dashboard"""
        figures = {}
        
        # Age distribution
        age_dist = data['demographics']['age_distribution']
        fig_age = px.pie(
            values=list(age_dist.values()),
            names=list(age_dist.keys()),
            title='Age Distribution'
        )
        figures['age_distribution'] = fig_age.to_json()
        
        # Condition prevalence
        condition_prev = data['clinical']['condition_prevalence']
        fig_prev = go.Figure([go.Bar(
            x=list(condition_prev.keys()),
            y=list(condition_prev.values())
        )])
        fig_prev.update_layout(title='Condition Prevalence')
        figures['condition_prevalence'] = fig_prev.to_json()
        
        return figures
    
    def create_treatment_analysis_dashboard(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create treatment analysis dashboard"""
        figures = {}
        
        # Treatment success rates
        success_data = data['treatment_success']['success_rates']
        fig_success = go.Figure([go.Bar(
            x=list(success_data.keys()),
            y=list(success_data.values())
        )])
        fig_success.update_layout(title='Treatment Success Rates')
        figures['treatment_success'] = fig_success.to_json()
        
        # Cost effectiveness
        cost_data = data['cost_effectiveness']
        fig_cost = go.Figure()
        for treatment, metrics in cost_data.items():
            fig_cost.add_trace(go.Scatter(
                x=['Cost', 'Success Rate', 'Cost per Success'],
                y=[metrics['avg_cost'], metrics['success_rate'], metrics['cost_per_success']],
                name=treatment,
                mode='lines+markers'
            ))
        fig_cost.update_layout(title='Treatment Cost-Effectiveness Analysis')
        figures['cost_effectiveness'] = fig_cost.to_json()
        
        return figures
    
    def create_temporal_analysis_dashboard(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create temporal analysis dashboard"""
        figures = {}
        
        # Admission trends
        admission_data = data['temporal']['admission_trends']
        fig_admissions = go.Figure([go.Scatter(
            x=admission_data['dates'],
            y=admission_data['values'],
            mode='lines+markers'
        )])
        fig_admissions.update_layout(title='Admission Trends')
        figures['admission_trends'] = fig_admissions.to_json()
        
        # Outcome trends
        outcome_data = data['temporal']['outcome_trends']
        fig_outcomes = go.Figure([go.Scatter(
            x=outcome_data['dates'],
            y=outcome_data['values'],
            mode='lines+markers'
        )])
        fig_outcomes.update_layout(title='Outcome Trends')
        figures['outcome_trends'] = fig_outcomes.to_json()
        
        return figures
    
    def create_comparative_analysis_dashboard(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create comparative analysis dashboard"""
        figures = {}
        
        # Treatment comparison
        treatment_data = data['comparative_analysis']
        fig_comparison = go.Figure()
        
        metrics = ['outcome', 'cost', 'duration']
        for metric in metrics:
            if metric in treatment_data:
                fig_comparison.add_trace(go.Bar(
                    name=metric.capitalize(),
                    x=list(treatment_data[metric].keys()),
                    y=list(treatment_data[metric].values())
                ))
        
        fig_comparison.update_layout(
            title='Treatment Comparison',
            barmode='group'
        )
        figures['treatment_comparison'] = fig_comparison.to_json()
        
        return figures