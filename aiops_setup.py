#!/usr/bin/env python3
"""
Simple AIOps POC Setup Script
Save this file as 'aiops_setup.py' and run: python aiops_setup.py
"""

import os
import json
from pathlib import Path

def create_project_structure():
    """Create the AIOps project structure"""
    print("Creating AIOps POC Project...")
    
    # Create directories
    directories = ["aiops_poc", "aiops_poc/.vscode", "aiops_poc/tests"]
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"Created: {directory}")

def create_requirements():
    """Create requirements.txt"""
    requirements = """streamlit>=1.28.0
pandas>=2.0.0
numpy>=1.24.0
scikit-learn>=1.3.0
plotly>=5.15.0
joblib>=1.3.0"""
    
    with open("aiops_poc/requirements.txt", "w", encoding="utf-8") as f:
        f.write(requirements)
    print("Created: requirements.txt")

def create_config():
    """Create config.py"""
    config_code = '''from dataclasses import dataclass

@dataclass
class Config:
    DB_PATH = "aiops_data.db"
    DEVICES = ["router-01", "switch-01", "server-01", "firewall-01"]
    CONTAMINATION_RATE = 0.05
    ANOMALY_THRESHOLD = -0.1
'''
    
    with open("aiops_poc/config.py", "w", encoding="utf-8") as f:
        f.write(config_code)
    print("Created: config.py")

def create_database():
    """Create database.py"""
    db_code = '''import sqlite3
import pandas as pd
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class AIOpsDatabase:
    def __init__(self, db_path="aiops_data.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY,
                timestamp DATETIME,
                device_id TEXT,
                cpu REAL,
                memory REAL,
                latency REAL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS anomalies (
                id INTEGER PRIMARY KEY,
                timestamp DATETIME,
                device_id TEXT,
                anomaly_score REAL,
                severity TEXT,
                description TEXT,
                status TEXT DEFAULT 'open'
            )
        """)
        
        conn.commit()
        conn.close()
    
    def insert_metrics(self, metrics_df):
        conn = sqlite3.connect(self.db_path)
        metrics_df.to_sql('metrics', conn, if_exists='append', index=False)
        conn.close()
    
    def get_recent_metrics(self, hours=24):
        conn = sqlite3.connect(self.db_path)
        query = f"""
            SELECT * FROM metrics 
            WHERE timestamp >= datetime('now', '-{hours} hours')
            ORDER BY timestamp DESC
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    
    def insert_anomaly(self, anomaly_data):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO anomalies (timestamp, device_id, anomaly_score, severity, description)
            VALUES (?, ?, ?, ?, ?)
        """, (
            anomaly_data['timestamp'],
            anomaly_data['device_id'], 
            anomaly_data['anomaly_score'],
            anomaly_data['severity'],
            anomaly_data['description']
        ))
        anomaly_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return anomaly_id
    
    def get_open_anomalies(self):
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM anomalies WHERE status = 'open'", conn)
        conn.close()
        return df
'''
    
    with open("aiops_poc/database.py", "w", encoding="utf-8") as f:
        f.write(db_code)
    print("Created: database.py")

def create_simulator():
    """Create data_simulator.py"""
    sim_code = '''import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
from config import Config

class NetworkDataSimulator:
    def __init__(self, config=None):
        self.config = config or Config()
        self.devices = self.config.DEVICES
    
    def generate_baseline_metrics(self, device_id, num_samples=1000):
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=24)
        timestamps = pd.date_range(start=start_time, end=end_time, periods=num_samples)
        
        # Generate realistic metrics
        cpu = np.random.normal(50, 15, num_samples).clip(0, 100)
        memory = np.random.normal(60, 12, num_samples).clip(0, 100)
        latency = np.random.normal(20, 5, num_samples).clip(1, 500)
        
        return pd.DataFrame({
            'timestamp': timestamps,
            'device_id': device_id,
            'cpu': cpu,
            'memory': memory,
            'latency': latency
        })
    
    def inject_anomaly(self, df, anomaly_type="cpu_spike"):
        df_copy = df.copy()
        n_samples = len(df_copy)
        
        start = random.randint(int(n_samples * 0.2), int(n_samples * 0.8))
        duration = random.randint(10, 50)
        end = min(start + duration, n_samples)
        
        if anomaly_type == "cpu_spike":
            df_copy.loc[start:end, 'cpu'] = np.random.uniform(85, 100, end - start + 1)
        elif anomaly_type == "memory_leak":
            df_copy.loc[start:end, 'memory'] = np.random.uniform(85, 95, end - start + 1)
        
        return df_copy
    
    def generate_all_device_data(self, inject_anomalies=True):
        all_data = []
        for device in self.devices:
            device_data = self.generate_baseline_metrics(device, 500)
            if inject_anomalies and random.random() < 0.3:
                device_data = self.inject_anomaly(device_data, "cpu_spike")
            all_data.append(device_data)
        
        return pd.concat(all_data, ignore_index=True)
    
    def simulate_real_time_data(self, device_id=None):
        if device_id is None:
            device_id = random.choice(self.devices)
        
        return {
            'timestamp': datetime.now(),
            'device_id': device_id,
            'cpu': float(np.random.normal(50, 15).clip(0, 100)),
            'memory': float(np.random.normal(60, 12).clip(0, 100)),
            'latency': float(np.random.normal(20, 5).clip(1, 500))
        }
'''
    
    with open("aiops_poc/data_simulator.py", "w", encoding="utf-8") as f:
        f.write(sim_code)
    print("Created: data_simulator.py")

def create_detector():
    """Create anomaly_detector.py"""
    detector_code = '''import numpy as np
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
'''
    
    with open("aiops_poc/anomaly_detector.py", "w", encoding="utf-8") as f:
        f.write(detector_code)
    print("Created: anomaly_detector.py")

def create_remediation():
    """Create remediation_engine.py"""
    remediation_code = '''from datetime import datetime
import time
import random

class RemediationEngine:
    def __init__(self, config=None, db=None):
        self.config = config
        self.db = db
        self.remediation_history = []
    
    def analyze_root_cause(self, anomaly_data):
        severity = anomaly_data['severity']
        
        if severity == 'high':
            root_cause = 'resource_overload'
            confidence = 0.8
            recommendations = ['Scale resources', 'Restart services']
        else:
            root_cause = 'performance_degradation'
            confidence = 0.5
            recommendations = ['Monitor system', 'Check logs']
        
        return {
            'root_cause': root_cause,
            'confidence': confidence,
            'recommendations': recommendations,
            'priority': severity
        }
    
    def should_auto_remediate(self, anomaly_data, rca_result):
        return anomaly_data['severity'] == 'high' and rca_result['confidence'] > 0.7
    
    def execute_remediation(self, anomaly_id, anomaly_data, rca_result):
        print(f"Executing remediation for anomaly {anomaly_id}")
        time.sleep(1)  # Simulate work
        
        success = random.random() > 0.2  # 80% success rate
        result = {
            'anomaly_id': anomaly_id,
            'success': success,
            'actions_taken': ['restart_service'],
            'execution_time': datetime.now()
        }
        
        self.remediation_history.append(result)
        return result
    
    def get_remediation_statistics(self):
        if not self.remediation_history:
            return {'total_remediations': 0, 'success_rate': 0.0}
        
        total = len(self.remediation_history)
        successful = sum(1 for r in self.remediation_history if r['success'])
        
        return {
            'total_remediations': total,
            'successful_remediations': successful,
            'success_rate': successful / total
        }
'''
    
    with open("aiops_poc/remediation_engine.py", "w", encoding="utf-8") as f:
        f.write(remediation_code)
    print("Created: remediation_engine.py")

def create_main():
    """Create main.py"""
    main_code = '''#!/usr/bin/env python3
import argparse
import logging
from config import Config
from database import AIOpsDatabase
from data_simulator import NetworkDataSimulator
from anomaly_detector import AnomalyDetector
from remediation_engine import RemediationEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIOpsDemo:
    def __init__(self):
        self.config = Config()
        self.db = AIOpsDatabase()
        self.simulator = NetworkDataSimulator(self.config)
        self.detector = AnomalyDetector(self.config)
        self.remediation = RemediationEngine(self.config, self.db)
    
    def setup_demo_data(self):
        logger.info("Setting up demo data...")
        demo_data = self.simulator.generate_all_device_data(inject_anomalies=True)
        self.db.insert_metrics(demo_data)
        
        logger.info("Training models...")
        results = self.detector.train_model(demo_data, device_specific=True)
        self.detector.save_models()
        
        logger.info("Setup complete!")
        return demo_data

def main():
    parser = argparse.ArgumentParser(description="AIOps POC")
    parser.add_argument("--setup", action="store_true", help="Setup demo data")
    parser.add_argument("--dashboard", action="store_true", help="Launch dashboard")
    
    args = parser.parse_args()
    demo = AIOpsDemo()
    
    if args.setup:
        demo.setup_demo_data()
    
    if args.dashboard:
        import subprocess
        subprocess.run(["streamlit", "run", "dashboard.py"])
    
    if not any([args.setup, args.dashboard]):
        print("Usage: python main.py --setup --dashboard")

if __name__ == "__main__":
    main()
'''
    
    with open("aiops_poc/main.py", "w", encoding="utf-8") as f:
        f.write(main_code)
    print("Created: main.py")

def create_dashboard():
    """Create dashboard.py"""
    dashboard_code = '''import streamlit as st
import pandas as pd
import plotly.express as px
from config import Config
from database import AIOpsDatabase
from data_simulator import NetworkDataSimulator
from anomaly_detector import AnomalyDetector
from remediation_engine import RemediationEngine

st.set_page_config(page_title="AIOps Dashboard", layout="wide")

@st.cache_resource
def initialize_components():
    config = Config()
    db = AIOpsDatabase()
    simulator = NetworkDataSimulator(config)
    detector = AnomalyDetector(config)
    remediation = RemediationEngine(config, db)
    return config, db, simulator, detector, remediation

config, db, simulator, detector, remediation = initialize_components()

st.title("AIOps Dashboard")
st.markdown("Real-time monitoring and anomaly detection")

# Sidebar controls
st.sidebar.title("Control Panel")

if st.sidebar.button("Refresh Data"):
    st.cache_data.clear()

if st.sidebar.button("Inject Test Anomaly"):
    test_data = simulator.simulate_real_time_data()
    test_data['cpu'] = 95.0
    test_data['memory'] = 90.0
    df = pd.DataFrame([test_data])
    db.insert_metrics(df)
    st.sidebar.success("Test anomaly injected!")

# Main content
col1, col2, col3, col4 = st.columns(4)

recent_metrics = db.get_recent_metrics(hours=1)
anomalies = db.get_open_anomalies()

with col1:
    device_count = len(recent_metrics['device_id'].unique()) if not recent_metrics.empty else 0
    st.metric("Active Devices", device_count)

with col2:
    st.metric("Open Anomalies", len(anomalies))

with col3:
    high_severity = len(anomalies[anomalies['severity'] == 'high']) if not anomalies.empty else 0
    st.metric("High Severity", high_severity)

with col4:
    if not recent_metrics.empty:
        avg_cpu = recent_metrics['cpu'].mean()
        st.metric("Avg CPU Usage", f"{avg_cpu:.1f}%")
    else:
        st.metric("Avg CPU Usage", "N/A")

# Quick setup
st.subheader("Quick Setup")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Generate Demo Data"):
        with st.spinner("Generating..."):
            demo_data = simulator.generate_all_device_data(inject_anomalies=True)
            db.insert_metrics(demo_data)
            st.success(f"Generated {len(demo_data)} data points!")

with col2:
    if st.button("Train Models"):
        with st.spinner("Training..."):
            recent_data = db.get_recent_metrics(hours=24)
            if not recent_data.empty:
                detector.train_model(recent_data, device_specific=True)
                st.success("Models trained!")
            else:
                st.error("No data available")

with col3:
    if st.button("Detect Anomalies"):
        if detector.is_trained:
            with st.spinner("Detecting..."):
                recent_data = db.get_recent_metrics(hours=6)
                if not recent_data.empty:
                    results = detector.detect_anomalies(recent_data)
                    anomalies_found = results[results['is_anomaly'] == True]
                    
                    for _, anomaly in anomalies_found.iterrows():
                        db.insert_anomaly({
                            'timestamp': anomaly['timestamp'],
                            'device_id': anomaly['device_id'],
                            'anomaly_score': anomaly['anomaly_score'],
                            'severity': anomaly['severity'],
                            'description': f"Detected {anomaly['severity']} severity anomaly"
                        })
                    
                    st.success(f"Detected {len(anomalies_found)} anomalies!")
                else:
                    st.error("No data available")
        else:
            st.error("Train models first")

# Charts
if not recent_metrics.empty:
    st.subheader("System Metrics")
    col1, col2 = st.columns(2)
    
    with col1:
        recent_24h = db.get_recent_metrics(hours=24)
        if not recent_24h.empty:
            recent_24h['timestamp'] = pd.to_datetime(recent_24h['timestamp'])
            fig = px.line(recent_24h, x='timestamp', y='cpu', color='device_id', title="CPU Usage")
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if not recent_24h.empty:
            fig = px.line(recent_24h, x='timestamp', y='memory', color='device_id', title="Memory Usage")
            st.plotly_chart(fig, use_container_width=True)

# Anomalies
st.subheader("Active Anomalies")
if not anomalies.empty:
    for _, anomaly in anomalies.iterrows():
        with st.expander(f"{anomaly['device_id']} - {anomaly['severity'].upper()}"):
            st.write(f"**Description:** {anomaly['description']}")
            st.write(f"**Score:** {anomaly['anomaly_score']:.3f}")
            st.write(f"**Time:** {anomaly['timestamp']}")
            
            if st.button(f"Remediate", key=f"rem_{anomaly['id']}"):
                rca = remediation.analyze_root_cause({
                    'device_id': anomaly['device_id'],
                    'severity': anomaly['severity'],
                    'timestamp': anomaly['timestamp']
                })
                
                if remediation.should_auto_remediate({'severity': anomaly['severity']}, rca):
                    result = remediation.execute_remediation(anomaly['id'], 
                        {'device_id': anomaly['device_id'], 'severity': anomaly['severity']}, rca)
                    if result['success']:
                        st.success("Remediation successful!")
                    else:
                        st.error("Remediation failed!")
else:
    st.info("No active anomalies")

# System health
if not recent_metrics.empty:
    st.subheader("System Health")
    devices = recent_metrics['device_id'].unique()
    cols = st.columns(len(devices))
    
    for i, device in enumerate(devices):
        device_data = recent_metrics[recent_metrics['device_id'] == device].iloc[-1]
        with cols[i]:
            if device_data['cpu'] > 80:
                status = "Critical"
            elif device_data['cpu'] > 60:
                status = "Warning"  
            else:
                status = "Healthy"
            
            st.markdown(f"**{device}**\n{status}\nCPU: {device_data['cpu']:.1f}%")
'''
    
    with open("aiops_poc/dashboard.py", "w", encoding="utf-8") as f:
        f.write(dashboard_code)
    print("Created: dashboard.py")

def create_vscode_config():
    """Create VS Code configuration"""
    settings = {
        "python.defaultInterpreterPath": "./venv/bin/python",
        "python.terminal.activateEnvironment": True,
        "files.exclude": {"**/__pycache__": True}
    }
    
    with open("aiops_poc/.vscode/settings.json", "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)
    
    tasks = {
        "version": "2.0.0",
        "tasks": [
            {
                "label": "Setup AIOps",
                "type": "shell",
                "command": "python",
                "args": ["main.py", "--setup"],
                "group": "build"
            },
            {
                "label": "Run Dashboard", 
                "type": "shell",
                "command": "streamlit",
                "args": ["run", "dashboard.py"],
                "group": "build"
            }
        ]
    }
    
    with open("aiops_poc/.vscode/tasks.json", "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=4)
    
    print("Created: VS Code configuration")

def create_readme():
    """Create README.md"""
    readme = '''# AIOps POC - Quick Start

## Setup
```bash
cd aiops_poc
pip install -r requirements.txt
python main.py --setup --dashboard
```

## Access
Dashboard: http://localhost:8501

## Demo Steps
1. Click "Generate Demo Data"
2. Click "Train Models" 
3. Click "Inject Test Anomaly"
4. Click "Detect Anomalies"
5. Click "Remediate" on detected anomaly

## VS Code
- Use Ctrl+Shift+P -> "Tasks: Run Task"
- Select "Setup AIOps" or "Run Dashboard"
'''
    
    with open("aiops_poc/README.md", "w", encoding="utf-8") as f:
        f.write(readme)
    print("Created: README.md")

def main():
    """Main setup function"""
    print("AIOps POC Setup")
    print("=" * 30)
    
    try:
        create_project_structure()
        create_requirements()
        create_config()
        create_database()
        create_simulator()
        create_detector()
        create_remediation()
        create_main()
        create_dashboard()
        create_vscode_config()
        create_readme()
        
        print("\n" + "=" * 30)
        print("Setup Complete!")
        print("\nNext Steps:")
        print("1. cd aiops_poc")
        print("2. pip install -r requirements.txt")
        print("3. python main.py --setup --dashboard")
        print("4. Open http://localhost:8501")
        print("\nVS Code: Open the 'aiops_poc' folder")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
