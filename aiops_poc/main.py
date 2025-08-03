#!/usr/bin/env python3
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
