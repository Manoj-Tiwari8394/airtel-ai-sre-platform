# Autonomous AI-SRE Telemetry Remediation Platform

An enterprise-grade, asynchronous AI-Powered Autonomous Remediation Platform designed to isolate and mitigate stateful database saturation incidents dynamically. Configured for high-scale microservice environments handling millions of Requests Per Second (RPS) across distributed network topologies.

## 🏢 Enterprise Architectural Context (Airtel Africa Scale)
In high-throughput telecommunication and fintech platforms (e.g., Airtel Money across 14 markets), cascading system degradation routinely stems from stateful bottlenecks rather than stateless compute tiers. When a merchant consumer executes an unindexed query string or sparks a flash traffic surge, connection pools within the persistent data layers (**MongoDB / PostgreSQL**) rapidly saturate.

[ Inbound Traffic ] ──► [ Imperva WAF ] ──► [ Kong API Gateway ] ──► [ Spring Boot Apps ] ──► [ Kafka ] ──► [ DBs (Mongo/PG) ]
│
┌──────────────────────────────────────────────────────────────────────────────────────────────────────────┘
│ (Slow Queries Trigger OpenTelemetry / Prometheus Alert)
▼
[ Prometheus / Otel Target Alert ] ──► [ Kafka Topic: 'sre.alerts' ]
│
▼
[ Asynchronous FastAPI Platform Pods ]
│
┌────────────────────────────────────┴────────────────────────────────────┐
▼ (Retrieves Target Runbooks & Schema Maps)                              ▼ (Orchestrates State & Logic)
[ Local FAISS Vector Index ]                                              [ Multi-Agent System (LangGraph) ]
│                                                                         │
│                                                                         ▼
│                                                                 1. Log Analyzer Agent
│                                                                 2. Database SRE Agent
│                                                                 3. Safety Guardrail Auditor Agent
│                                                                         │
▼                                                                         ▼
[ MLflow Observability Server ] ◄─────────────────────────────────────── [ Generates Fine-Grained Hot-Fix Script ]


### The Systemic Breakdown:
1. **Traditional Fallback Strategy (Brittle):** Conventional SRE automation applies blunt mitigation tactics, such as completely blacklisting the merchant partner at the **Imperva WAF** or **Kong API Gateway** perimeter, causing significant transaction revenue drop.
2. **AI-Driven Remediation (Targeted):** This platform intercepts critical **OpenTelemetry/Prometheus** alert signals. It utilizes **Retrieval-Augmented Generation (RAG)** via an in-memory **FAISS vector database** to fetch localized structural schemas and system post-mortems, processes the incident path through a stateful multi-agent system, and dynamically applies a micro-targeted patch configuration (e.g., dynamic index deployment or fine-grained Kong consumer rate-limiting injection) without breaking concurrent valid traffic.

---

## 🛠️ Technology Stack & Platform Capabilities
* **Ingress Gateway Framework:** Asynchronous `FastAPI` configured with typed `Pydantic` schema verification loops.
* **Orchestration Logic:** Stateful Multi-Agent graphs orchestrating distinct functional micro-nodes (**Log Analysis, Reason Engine, and Validation Auditor**).
* **Grounding Layer (RAG):** Fast Facebook AI Similarity Search (`FAISS`) local vector storage matrix combined with `sentence-transformers` models.
* **Observability Suite:** Full execution parameters, inference latencies, token consumption behaviors, and runtime execution script outputs tracked natively via an `MLflow` telemetry framework.
* **Production Deployment Layout:** Declarative Kubernetes resources optimized with high-speed shared memory storage maps (`/dev/shm`) passed exclusively via the `NVIDIA GPU Device Plugin`.
* **Local Continuous Integration Setup:** Localized replication cluster leveraging `Kind (Kubernetes in Docker)` inside `WSL`, driven by a lightweight `Ollama CPU-only` model configuration to support fast developer loops with zero cloud budget requirements.

---

## 📂 Project Repository Structure
```text
airtel-ai-sre-platform/
├── README.md                  # System Documentation Matrix
├── config/
│   └── platform-params.yaml   # Externalized Platform Architecture Settings
├── manifests/                 # Declarative Kubernetes System Templates
│   ├── namespace.yaml
│   ├── faiss-pvc.yaml
│   ├── app-deployment.yaml    # Local Kind CPU Application Manifest
│   ├── vllm-gpu-engine.yaml   # Production Bare-Metal GPU Manifest
│   └── vllm-service.yaml
├── src/                       # Production Source Core Engine Modules
│   ├── __init__.py
│   ├── config.py              # Environmental & Configuration System Parser
│   ├── vector_pipeline.py     # Local FAISS Ingestion & Encoding Pipelines
│   ├── agent_graph.py         # Multi-Agent Stateful Reasoning Engine Nodes
│   └── main.py                # FastAPI Engine Application Controller Entrypoint
└── test_harness.py            # End-to-End Simulation Testing System
🚀 Local Development Runbook (CPU-Only / Kind Configuration)
This environment is designed to execute locally on consumer laptop hardware without requiring dedicated graphics cards (GPUs) by mapping workloads to a high-speed, localized CPU configuration.

Prerequisites
Ensure your WSL terminal environment contains Docker Desktop, Python 3.10+, and kubectl before starting initialization.

1. Provision the Local Kubernetes Cluster
Spin up a local cluster using Kind inside your WSL terminal layer:

Bash
# Download and install the Kind runtime binary engine
curl -Lo ./kind [https://kind.sigs.k8s.io/dl/v0.20.0/kind-linux-amd64](https://kind.sigs.k8s.io/dl/v0.20.0/kind-linux-amd64)
chmod +x ./kind
sudo mv ./kind /usr/local/bin/kind

# Spin up a localized, lightweight CPU cluster environment
kind create cluster --name airtel-aiops-cluster
2. Configure Your Environment Secrets
Generate an isolated local environmental settings file in your project root:

Bash
touch .env
chmod 600 .env
Append your private credentials securely into .env:

Plaintext
GEMINI_API_KEY="AIzaSyYourActualSecureGeminiKeyHereFromGoogleStudio"
3. Setup and Run the Local CPU Inference Engine
Instead of utilizing heavy GPU dependencies locally, launch an optimized CPU instance of Ollama via Docker and download a lightweight model:

Bash
# Run a CPU-only isolated container instance mapping standard API ports
docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama-cpu ollama/ollama:latest

# Pull the tiny model file asynchronously into your local disk space
docker exec -it ollama-cpu ollama pull llama3.2:1b
4. Execute Data Ingestion & Launch Telemetry Servers
Install system python libraries and build the vector database engine context:

Bash
# Install local platform dependencies
pip install fastapi uvicorn requests pyyaml sentence-transformers faiss-cpu mlflow google-genai

# Configure python execution module mappings
export PYTHONPATH=$PYTHONPATH:$(pwd)

# Execute the local data ingestion loop to write your FAISS data matrix index
python3 src/vector_pipeline.py --mode ingest

# Launch your MLflow tracking server dashboard in the background
mlflow server --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000 &
5. Launch the Platform Gateway & Verify Remediation Paths
Bash
# Boot the FastAPI Web Ingress Engine
uvicorn src.main:app --host 127.0.0.1 --port 8000 --reload
Open a separate terminal shell, re-export your variables, and fire the automated testing harness script to execute a simulated database crash remediation path:

Bash
python3 test_harness.py
📊 MLOps & Production Observability Metrics
Every individual automated incident recovery path is captured inside the tracking server dashboards (http://127.0.0.1:5000), registering:

end_to_end_latency_ms: Continuous metric capturing processing performance speed.

guardrail_safety_score: LLM-as-a-Judge safety validation score (Blocks executions < 4).

remediation_history/applied_patch.sh: Immutable code artifact preserving the exact generated shell or database command string executed for complete compliance audit lineage.