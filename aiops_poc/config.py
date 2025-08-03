from dataclasses import dataclass

@dataclass
class Config:
    DB_PATH = "aiops_data.db"
    DEVICES = ["router-01", "switch-01", "server-01", "firewall-01"]
    CONTAMINATION_RATE = 0.05
    ANOMALY_THRESHOLD = -0.1
