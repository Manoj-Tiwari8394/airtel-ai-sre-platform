"""
Airtel AIOps Application Entrypoint Gateway
Responsibility: High-Throughput REST Ingress Server with integrated MLflow telemetry streams.
"""

import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mlflow
from src.config import PlatformConfig
from src.agent_graph import SREWorkflowOrchestrator, PlatformState

# Instantiate global settings parameters from our configurations file
config_instance = PlatformConfig()

# Configure active system connection paths targeting the MLflow server infrastructure
mlflow.set_tracking_uri(config_instance.mlflow_uri)
mlflow.set_experiment(config_instance.experiment_name)

app = FastAPI(
    title="Airtel Enterprise AI-SRE Recovery Platform Gateway",
    description="Asynchronous Ingress Webhook endpoint capturing OTel infrastructure event drops."
)

# Instantiate our multi-agent workflow controller orchestrator instance
orchestrator = SREWorkflowOrchestrator(config_instance)

class TelemetryIncidentPayload(BaseModel):
    """Pydantic model enforcing typing schemas on incoming JSON payloads."""
    source_service: str
    telemetry_payload_string: str

@app.get("/health")
def system_health_check():
    """Simple health endpoint used by Kubernetes readiness and liveness probes."""
    return {"status": "ONLINE", "timestamp": time.time()}

@app.post("/api/v1/sre/remediate")
async def handle_alert_remediation(payload: TelemetryIncidentPayload):
    """Processes system incidents asynchronously and logs full execution details to MLflow."""
    start_time = time.time()
    
    # Initialize an isolated tracking transaction wrapper block inside MLflow
    with mlflow.start_run(run_name="automated_sre_remediation_run"):
        # Log input configuration values as metadata tags
        mlflow.log_param("alerting_source_service", payload.source_service)
        mlflow.log_param("inference_model_target", config_instance.model_name)
        
        # Initialize our system workflow state dictionary
        state: PlatformState = {
            "target_cluster": payload.source_service,
            "telemetry_payload": payload.telemetry_payload_string,
            "matched_runbook": "",
            "generated_patch": "",
            "safety_rating": 0,
            "audit_feedback": ""
        }
        
        try:
            # Route the state through Node 1: Runbook Retrieval
            state.update(orchestrator.runbook_retrieval_node(state))
            
            # Route the state through Node 2: Anomaly Reasoning
            state.update(orchestrator.anomaly_reasoning_node(state))
            
            # Route the state through Node 3: Safety Guardrail Auditor
            state.update(orchestrator.validation_guardrail_node(state))
            
            # Calculate end-to-end processing execution time overhead
            latency_overhead_ms = (time.time() - start_time) * 1000
            
            # Stream tracking metrics straight to the remote telemetry storage server
            mlflow.log_metric("end_to_end_latency_ms", latency_overhead_ms)
            mlflow.log_metric("guardrail_safety_score", state["safety_rating"])
            
            # Commit the final code patch as a compliance text log artifact
            mlflow.log_text(state["generated_patch"], "remediation_history/applied_patch.sh")
            
            # If our safety checker flags a risky rating, block execution and throw a warning
            if state["safety_rating"] < 4:
                raise HTTPException(
                    status_code=422,
                    detail=f"Safety Refusal: Automated patch rejected by Auditor Node. Reason: {state['audit_feedback']}"
                )
                
            return {
                "status": "MITIGATION_EXECUTED",
                "execution_metrics": f"{latency_overhead_ms:.2f}ms",
                "enforced_script": state["generated_patch"],
                "safety_audit_grade": state["safety_rating"]
            }
            
        except HTTPException as http_exc:
            # Pass typed HTTP errors out clearly without swallowing validation details
            mlflow.set_tag("execution_status", "REJECTED_BY_AUDITOR")
            raise http_exc
        except Exception as system_err:
            # Capture unexpected infrastructure exceptions safely
            mlflow.log_param("execution_status", "CRITICAL_RUNTIME_FAILED")
            mlflow.set_tag("exception_string", str(system_err))
            raise HTTPException(
                status_code=500,
                detail=f"Internal Core Telemetry Routing Failure: {str(system_err)}"
            )