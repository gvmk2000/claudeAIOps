import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
from config import Config

class AnomalyDetector:
    def __init__(self, config=None):
        self.config = config or Config()
        self.models = {}
        self.scalers = {}
        self.feature_columns = ['cpu', 'memory', 'latency']
        self.is_trained = False
    
    def preprocess_data(self, df, device_id=None, fit_scaler=False):
        df_processed = df.copy()
        df_processed[self.feature_columns] = df_processed[self.feature_columns].fillna(
            df_processed[self.feature_columns].median()
        )
        
        features = df_processed[self.feature_columns].values
        
        if device_id:
            if device_id not in self.scalers:
                self.scalers[device_id] = StandardScaler()
            
            if fit_scaler:
                features = self.scalers[device_id].fit_transform(features)
            else:
                features = self.scalers[device_id].transform(features)
        
        return features
    
    def train_model(self, df, device_specific=True):
        training_results = {}
        
        if device_specific:
            for device in df['device_id'].unique():
                device_data = df[df['device_id'] == device].copy()
                
                if len(device_data) < 50:
                    continue
                
                features = self.preprocess_data(device_data, device, fit_scaler=True)
                
                model = IsolationForest(
                    contamination=self.config.CONTAMINATION_RATE,
                    random_state=42,
                    n_estimators=100
                )
                model.fit(features)
                self.models[device] = model
                
                predictions = model.predict(features)
                anomaly_rate = (predictions == -1).mean()
                training_results[device] = {
                    'samples': len(device_data),
                    'anomaly_rate': anomaly_rate
                }
        
        self.is_trained = True
        return training_results
    
    def detect_anomalies(self, df):
        if not self.is_trained:
            raise ValueError("Models must be trained first")
        
        results = []
        for device in df['device_id'].unique():
            device_data = df[df['device_id'] == device].copy()
            
            if device in self.models:
                model = self.models[device]
                features = self.preprocess_data(device_data, device)
                
                anomaly_scores = model.decision_function(features)
                predictions = model.predict(features)
                
                device_data['anomaly_score'] = anomaly_scores
                device_data['is_anomaly'] = predictions == -1
                device_data['severity'] = ['high' if s < -0.3 else 'medium' if s < 0 else 'normal' 
                                          for s in anomaly_scores]
                results.append(device_data)
        
        return pd.concat(results, ignore_index=True) if results else pd.DataFrame()
    
    def detect_real_time_anomaly(self, data_point):
        if not self.is_trained:
            raise ValueError("Models must be trained first")
        
        device_id = data_point['device_id']
        if device_id not in self.models:
            raise ValueError(f"No model for device {device_id}")
        
        df = pd.DataFrame([data_point])
        features = self.preprocess_data(df, device_id)
        model = self.models[device_id]
        
        anomaly_score = model.decision_function(features)[0]
        is_anomaly = model.predict(features)[0] == -1
        severity = 'high' if anomaly_score < -0.3 else 'medium' if anomaly_score < 0 else 'normal'
        
        return {
            'timestamp': data_point['timestamp'],
            'device_id': device_id,
            'anomaly_score': float(anomaly_score),
            'is_anomaly': bool(is_anomaly),
            'severity': severity,
            'description': f"{severity} severity anomaly detected"
        }
    
    def save_models(self, filepath="anomaly_models.pkl"):
        joblib.dump({
            'models': self.models,
            'scalers': self.scalers,
            'is_trained': self.is_trained
        }, filepath)
    
    def load_models(self, filepath="anomaly_models.pkl"):
        try:
            data = joblib.load(filepath)
            self.models = data['models']
            self.scalers = data['scalers'] 
            self.is_trained = data['is_trained']
        except FileNotFoundError:
            print(f"Model file {filepath} not found")
