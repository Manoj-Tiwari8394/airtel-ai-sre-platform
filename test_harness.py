"""
Airtel AIOps Verification Test Harness
Responsibility: Simulating production telemetry incidents and testing end-to-end platform recovery flows.
"""

import sys
import subprocess
import requests
import json

def verify_system_integration():
    """Fires a mock incident webhook payload to verify system processing logic."""
    target_url = "http://127.0.0.1:8000/api/v1/sre/remediate"
    
    # Simulate a critical transaction database saturation alert
    mock_incident_payload = {
        "source_service": "mongodb-transactions-cluster0.nigeria.internal",
        "telemetry_payload_string": (
            "CRITICAL EXHAUSTION DETECTED: active_connections=14850 pool_saturation=98% "
            "latency=4900ms trace_error: unindexed field lookup encountered on collection 'transactions' "
            "originating from consumer ID: merchant_bet_africa_9984"
        )
    }
    
    headers = {"Content-Type": "application/json"}
    
    print("=====================================================================")
    print("      LAUNCHING ENTERPRISE AIOPS INTEGRATION VERIFICATION SYSTEM     ")
    print("=====================================================================\n")
    
    try:
        print(f"[Test Action] Connecting to: {target_url}...")
        response = requests.post(target_url, data=json.dumps(mock_incident_payload), headers=headers)
        
        print(f"[Test Output] HTTP Response Code Captured: {response.status_code}")
        print("---------------------------------------------------------------------")
        print("Parsed Output Data Payload JSON:")
        print(json.dumps(response.json(), indent=2))
        print("---------------------------------------------------------------------")
        
        if response.status_code == 200:
            print("\n[Result Status] INTEGRATION SUCCESSFUL: System resolved incident successfully.")
        else:
            print(f"\n[Result Status] INTEGRATION ANOMALY: Server returned error state code ({response.status_code})")
            
    except requests.exceptions.ConnectionError:
        print("\n[Result Status] FAILURE: Ingress Gateway Server offline. Did you run 'uvicorn src.main:app' first?")
        sys.exit(1)

if __name__ == "__main__":
    verify_system_integration()