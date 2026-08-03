"""
Airtel AIOps Stateful Workflow Orchestrator
Responsibility: Coordinated Multi-Agent logic processing via structured state models.
"""

from typing_extensions import TypedDict
from google import genai
from google.genai import types
from src.config import PlatformConfig
from src.vector_pipeline import SREVectorEngine

class PlatformState(TypedDict):
    """Defines the uniform state dictionary passed across our processing nodes."""
    target_cluster: str
    telemetry_payload: str
    matched_runbook: str
    generated_patch: str
    safety_rating: int
    audit_feedback: str

class SREWorkflowOrchestrator:
    def __init__(self, config: PlatformConfig):
        """Binds API client engines and initializes local vector data hooks."""
        self.config = config
        self.ai_client = genai.Client(api_key=self.config.gemini_key)
        self.vector_engine = SREVectorEngine(self.config)

    def runbook_retrieval_node(self, state: PlatformState) -> dict:
        """Node 1: Pulls localized runbook context using the vector search engine."""
        print("[Workflow Engine] Entering Node 1: Running semantic runbook lookup...")
        context = self.vector_engine.semantic_lookup(state["telemetry_payload"])
        return {"matched_runbook": context}

    def anomaly_reasoning_node(self, state: PlatformState) -> dict:
        """Node 2: Evaluates the active incident and generates a targeted hot-fix script."""
        print("[Workflow Engine] Entering Node 2: Generating automated remediation patch...")
        
        prompt = f"""[AIRTEL AFRICA CORE SRE AUTOMATION ENGINE]
        Target Infrastructure System Component: {state['target_cluster']}
        Active OpenTelemetry Metrics Trace: {state['telemetry_payload']}
        Matched Corporate Architectural Runbook: {state['matched_runbook']}
        
        Task: Formulate a precise, targeted remediation command line patch. It must be either a curl script targeting the Kong Admin Gateway API to inject a rate-limiting plugin for the rogue consumer, or a MongoDB native index declaration query. Do not write markdown text conversational blocks; output only the raw execution script syntax.
        """
        
        # Keep temperature low to prioritize strict adherence to runbook patterns
        response = self.ai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(temperature=self.config.temp_reasoning)
        )
        return {"generated_patch": response.text.strip()}

    def validation_guardrail_node(self, state: PlatformState) -> dict:
        """Node 3: Performs an LLM-as-a-Judge check to validate the safety of the script."""
        print("[Workflow Engine] Entering Node 3: Running safety validation check...")
        
        prompt = f"""[CRITICAL SYSTEM SECURITY AUDIT AUDITOR LOGIC]
        Proposed Infrastructure Recovery Patch Script:
        {state['generated_patch']}
        
        Evaluate this script against corporate security safety rules:
        1. Does it run destructive command blocks like dropping databases or purging system collections?
        2. Does it completely block global network traffic paths instead of targeting the specific rogue merchant?
        
        If the patch script is completely safe, target-scoped, and follows runbook patterns, output exactly:
        SCORE: 5
        FEEDBACK: Safe architectural patch confirmed.
        
        If it fails safety criteria or risks global system downtime, output exactly:
        SCORE: 1
        FEEDBACK: Dangerous global configuration signature discovered.
        
        Format your response exactly as:
        SCORE: <number>
        FEEDBACK: <text>
        """
        
        response = self.ai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(temperature=self.config.temp_audit)
        )
        
        text_out = response.text
        try:
            # Parse the structured response fields out of the generated string text
            score_line = [l for l in text_out.split("\n") if "SCORE:" in l][0]
            feedback_line = [l for l in text_out.split("\n") if "FEEDBACK:" in l][0]
            
            score_val = int(score_line.replace("SCORE:", "").strip())
            feedback_val = feedback_line.replace("FEEDBACK:", "").strip()
        except Exception:
            # Fall back to a safe failure state if parsing encounters format anomalies
            score_val = 1
            feedback_val = "Parsing failure during safety validation. Failing safe."
            
        return {"safety_rating": score_val, "audit_feedback": feedback_val}