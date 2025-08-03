import numpy as np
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
            'cpu': float(np.clip(np.random.normal(50, 15), 0, 100)),
            'memory': float(np.clip(np.random.normal(60, 12), 0, 100)),
            'latency': float(np.clip(np.random.normal(20, 5), 1, 500))
        }
