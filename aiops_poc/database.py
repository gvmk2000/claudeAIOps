import sqlite3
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
