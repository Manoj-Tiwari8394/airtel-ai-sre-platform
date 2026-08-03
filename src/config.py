"""
Airtel AIOps System Configuration Manager
Responsibility: Parsing system variables and managing environmental parameters securely.
"""

import os
import yaml

class PlatformConfig:
    def __init__(self, config_path: str = "config/platform-params.yaml"):
        """Reads and maps external infrastructure parameters."""
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Critical System Configuration file missing at: {config_path}")
            
        with open(config_path, "r") as f:
            self.cfg = yaml.safe_load(f)
            
        # Telemetry Ingress Mapping Definitions
        self.mlflow_uri = self.cfg["telemetry"]["mlflow_tracking_uri"]
        self.experiment_name = self.cfg["telemetry"]["experiment_name"]
        
        # Core Model Parameter Configurations
        self.model_endpoint = self.cfg["model"]["engine_endpoint"]
        self.model_name = self.cfg["model"]["model_name"]
        self.embed_name = self.cfg["model"]["embedding_name"]
        self.temp_reasoning = float(self.cfg["model"]["temperature_reasoning"])
        self.temp_audit = float(self.cfg["model"]["temperature_audit"])
        
        # Vector Engine Configuration Limits
        self.chunk_size = int(self.cfg["vector_store"]["chunk_size"])
        self.chunk_overlap = int(self.cfg["vector_store"]["chunk_overlap"])
        self.index_path = self.cfg["vector_store"]["index_path"]
        
        # Verify and bind critical API credentials from environment parameters
        self.gemini_key = os.environ.get("GEMINI_API_KEY")
        if not self.gemini_key:
            # Fallback placeholder for structural testing; overridden at runtime by terminal sessions
            self.gemini_key = "MOCK_DEVELOPMENT_ENVIRONMENT_KEY"