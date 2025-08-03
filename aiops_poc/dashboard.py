import streamlit as st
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
