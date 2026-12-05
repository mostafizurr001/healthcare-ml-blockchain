from typing import Dict, List, Any
import numpy as np
import pandas as pd
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

class HealthcareAnalytics:
    def __init__(self):
        self.scaler = StandardScaler()
        
    def process_time_series(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Process time series health data for visualization"""
        df = pd.DataFrame(data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        vital_trends = {
            'heart_rate': self._calculate_trends(df, 'heart_rate'),
            'blood_pressure': self._calculate_trends(df, ['blood_pressure_systolic', 'blood_pressure_diastolic']),
            'oxygen_saturation': self._calculate_trends(df, 'oxygen_saturation')
        }
        
        return {
            'vital_trends': vital_trends,
            'anomalies': self._detect_vital_anomalies(df),
            'statistics': self._calculate_statistics(df)
        }
    
    def generate_patient_risk_visualization(self, predictions: np.ndarray, 
                                         features: List[str], 
                                         feature_values: np.ndarray) -> Dict[str, Any]:
        """Generate risk visualization for patient data"""
        # Dimension reduction for feature visualization
        tsne = TSNE(n_components=2, random_state=42)
        features_2d = tsne.fit_transform(self.scaler.fit_transform(feature_values))
        
        # Create scatter plot
        scatter_data = {
            'x': features_2d[:, 0].tolist(),
            'y': features_2d[:, 1].tolist(),
            'risk_score': predictions.tolist(),
            'features': features
        }
        
        # Generate feature importance plot
        importance_data = self._calculate_feature_importance(feature_values, predictions, features)
        
        return {
            'scatter_plot': scatter_data,
            'feature_importance': importance_data,
            'risk_distribution': self._calculate_risk_distribution(predictions)
        }
    
    def generate_population_health_metrics(self, patient_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate population health metrics and visualizations"""
        df = pd.DataFrame(patient_data)
        
        age_groups = self._analyze_age_distribution(df)
        condition_prevalence = self._analyze_condition_prevalence(df)
        treatment_outcomes = self._analyze_treatment_outcomes(df)
        
        return {
            'demographics': {
                'age_distribution': age_groups,
                'gender_distribution': df['gender'].value_counts().to_dict(),
                'ethnicity_distribution': df['ethnicity'].value_counts().to_dict()
            },
            'clinical': {
                'condition_prevalence': condition_prevalence,
                'treatment_outcomes': treatment_outcomes,
                'risk_stratification': self._stratify_population_risk(df)
            },
            'temporal': {
                'admission_trends': self._analyze_temporal_trends(df, 'admissions'),
                'outcome_trends': self._analyze_temporal_trends(df, 'outcomes')
            }
        }
    
    def generate_treatment_effectiveness_analysis(self, 
                                               treatment_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze and visualize treatment effectiveness"""
        df = pd.DataFrame(treatment_data)
        
        treatment_success = self._analyze_treatment_success(df)
        comparative_analysis = self._compare_treatments(df)
        cost_effectiveness = self._analyze_cost_effectiveness(df)
        
        return {
            'treatment_success': treatment_success,
            'comparative_analysis': comparative_analysis,
            'cost_effectiveness': cost_effectiveness,
            'recommendations': self._generate_treatment_recommendations(df)
        }
    
    def _calculate_trends(self, df: pd.DataFrame, columns: Any) -> Dict[str, Any]:
        """Calculate trends for vital signs"""
        if isinstance(columns, list):
            trends = df[columns].rolling(window=5).mean().to_dict('list')
        else:
            trends = df[columns].rolling(window=5).mean().to_dict()
        
        return {
            'values': trends,
            'trend_direction': 'increasing' if df[columns].diff().mean().mean() > 0 else 'decreasing'
        }
    
    def _detect_vital_anomalies(self, df: pd.DataFrame) -> Dict[str, List[Dict[str, Any]]]:
        """Detect anomalies in vital signs"""
        vital_signs = ['heart_rate', 'blood_pressure_systolic', 'oxygen_saturation']
        anomalies = {}
        
        for vital in vital_signs:
            if vital in df.columns:
                mean = df[vital].mean()
                std = df[vital].std()
                anomalies[vital] = df[df[vital] > mean + 2*std].index.tolist()
        
        return anomalies
    
    def _calculate_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate basic statistics for vital signs"""
        vital_signs = ['heart_rate', 'blood_pressure_systolic', 'oxygen_saturation']
        stats = {}
        
        for vital in vital_signs:
            if vital in df.columns:
                stats[vital] = {
                    'mean': df[vital].mean(),
                    'median': df[vital].median(),
                    'std': df[vital].std(),
                    'min': df[vital].min(),
                    'max': df[vital].max()
                }
        
        return stats
    
    def _calculate_feature_importance(self, features: np.ndarray, 
                                   predictions: np.ndarray, 
                                   feature_names: List[str]) -> Dict[str, float]:
        """Calculate feature importance scores"""
        from sklearn.ensemble import RandomForestRegressor
        rf = RandomForestRegressor(n_estimators=100, random_state=42)
        rf.fit(features, predictions)
        
        return dict(zip(feature_names, rf.feature_importances_))
    
    def _calculate_risk_distribution(self, predictions: np.ndarray) -> Dict[str, List[float]]:
        """Calculate risk score distribution"""
        hist, bins = np.histogram(predictions, bins=10, range=(0, 1))
        return {
            'histogram': hist.tolist(),
            'bins': bins.tolist(),
            'mean': float(np.mean(predictions)),
            'median': float(np.median(predictions))
        }
    
    def _analyze_age_distribution(self, df: pd.DataFrame) -> Dict[str, int]:
        """Analyze age distribution in population"""
        df['age_group'] = pd.cut(df['age'], bins=[0, 18, 35, 50, 65, 100],
                                labels=['0-18', '19-35', '36-50', '51-65', '65+'])
        return df['age_group'].value_counts().to_dict()
    
    def _analyze_condition_prevalence(self, df: pd.DataFrame) -> Dict[str, float]:
        """Analyze prevalence of different conditions"""
        if 'diagnoses' in df.columns:
            conditions = df['diagnoses'].explode()
            return conditions.value_counts(normalize=True).to_dict()
        return {}
    
    def _analyze_treatment_outcomes(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze treatment outcomes"""
        if 'outcome' in df.columns and 'treatment' in df.columns:
            outcomes = df.groupby('treatment')['outcome'].value_counts(normalize=True).unstack()
            return outcomes.to_dict()
        return {}
    
    def _stratify_population_risk(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Stratify population by risk levels"""
        if 'risk_score' in df.columns:
            df['risk_level'] = pd.qcut(df['risk_score'], q=3, 
                                     labels=['Low', 'Medium', 'High'])
            return df.groupby('risk_level')['patient_id'].apply(list).to_dict()
        return {}
    
    def _analyze_temporal_trends(self, df: pd.DataFrame, metric: str) -> Dict[str, Any]:
        """Analyze temporal trends in health metrics"""
        if 'timestamp' in df.columns and metric in df.columns:
            daily_counts = df.resample('D', on='timestamp')[metric].count()
            return {
                'dates': daily_counts.index.strftime('%Y-%m-%d').tolist(),
                'values': daily_counts.values.tolist()
            }
        return {}
    
    def _analyze_treatment_success(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze treatment success rates"""
        if 'treatment' in df.columns and 'outcome' in df.columns:
            success_rates = df.groupby('treatment')['outcome'].apply(
                lambda x: (x == 'success').mean()
            ).to_dict()
            return {
                'success_rates': success_rates,
                'sample_sizes': df['treatment'].value_counts().to_dict()
            }
        return {}
    
    def _compare_treatments(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Compare different treatments"""
        if 'treatment' in df.columns and 'outcome' in df.columns:
            comparison = df.pivot_table(
                index='treatment',
                values=['outcome', 'cost', 'duration'],
                aggfunc={
                    'outcome': lambda x: (x == 'success').mean(),
                    'cost': 'mean',
                    'duration': 'mean'
                }
            )
            return comparison.to_dict()
        return {}
    
    def _analyze_cost_effectiveness(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze cost effectiveness of treatments"""
        if all(col in df.columns for col in ['treatment', 'cost', 'outcome']):
            cost_effectiveness = df.groupby('treatment').apply(
                lambda x: {
                    'avg_cost': x['cost'].mean(),
                    'success_rate': (x['outcome'] == 'success').mean(),
                    'cost_per_success': x['cost'].mean() / (x['outcome'] == 'success').mean()
                }
            ).to_dict()
            return cost_effectiveness
        return {}
    
    def _generate_treatment_recommendations(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Generate treatment recommendations based on analysis"""
        recommendations = []
        
        if all(col in df.columns for col in ['treatment', 'outcome', 'cost']):
            # Analyze each treatment
            for treatment in df['treatment'].unique():
                treatment_data = df[df['treatment'] == treatment]
                success_rate = (treatment_data['outcome'] == 'success').mean()
                avg_cost = treatment_data['cost'].mean()
                
                recommendations.append({
                    'treatment': treatment,
                    'success_rate': success_rate,
                    'cost_effectiveness': success_rate / avg_cost if avg_cost > 0 else 0,
                    'recommended_for': self._determine_suitable_patients(treatment_data)
                })
        
        return recommendations
    
    def _determine_suitable_patients(self, treatment_data: pd.DataFrame) -> List[str]:
        """Determine patient characteristics suitable for treatment"""
        suitable_characteristics = []
        
        if 'age' in treatment_data.columns:
            best_age_range = treatment_data[treatment_data['outcome'] == 'success']['age'].agg(['mean', 'std'])
            suitable_characteristics.append(f"Age range: {best_age_range['mean']:.0f} ± {best_age_range['std']:.0f} years")
        
        if 'condition_severity' in treatment_data.columns:
            best_severity = treatment_data[treatment_data['outcome'] == 'success']['condition_severity'].mode().iloc[0]
            suitable_characteristics.append(f"Condition severity: {best_severity}")
        
        return suitable_characteristics