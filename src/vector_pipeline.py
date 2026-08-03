"""
Airtel AIOps Semantic Retrieval Engine
Responsibility: Processing raw text runbooks and managing FAISS vector lookup matrices.
"""

import os
import argparse
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from src.config import PlatformConfig

class SREVectorEngine:
    def __init__(self, config: PlatformConfig):
        """Initializes the text embedding model transformer and checks storage layouts."""
        self.config = config
        # Load the processing model to convert text strings to 384-dimensional vectors
        self.embedder = SentenceTransformer(self.config.embed_name)
        
        # Core in-memory lookup data registry matching exact cluster architecture profiles
        self.runbook_knowledge_base = {
            0: (
                "RUNBOOK-MONGODB-01: High connection pool saturation on MongoDB clusters is mitigated by identifying the blocking query and deploying a target index, or by executing a Kong administrative API call to enforce an immediate rate-limiting configuration of 100 RPS on the rogue merchant's Consumer ID."
            ),
            1: (
                "RUNBOOK-KONG-02: Cascading upstream HTTP 500 timeouts inside Spring Boot microservices indicate connection leaks. Apply immediate thread-pool isolation flags via Kong plugin routing configurations."
            ),
            2: (
                "RUNBOOK-POSTGRESQL-03: Thread lockup on Postgres primary transactional ledgers is remediated by immediately tuning the connection pool allocation ceiling or killing long-running idle transactions using pg_terminate_backend commands."
            )
        }

    def execute_ingestion(self):
        """Converts raw text runbooks into high-dimensional vector arrays and writes them to disk."""
        print("[Vector Engine] Compiling enterprise system knowledge models...")
        
        # Extract individual text records from our knowledge repository
        text_records = [self.runbook_knowledge_base[key] for key in sorted(self.runbook_knowledge_base.keys())]
        
        # Generate mathematical embeddings vectors matching spatial structural dimensions
        embeddings = self.embedder.encode(text_records)
        dimension = embeddings.shape[1]
        
        # Instantiate a clean L2 Flat Euclidean Index via FAISS
        index = faiss.IndexFlatL2(dimension)
        
        # Cast vector arrays to 32-bit floating-point arrays for performance compatibility
        index.add(np.array(embeddings).astype("float32"))
        
        # Ensure target storage folder structure is clean on disk
        os.makedirs(os.path.dirname(self.config.index_path), exist_ok=True)
        
        # Commit the generated index matrix file to disk
        faiss.write_index(index, self.config.index_path)
        print(f"[Vector Engine] Success: Saved FAISS data index to: {self.config.index_path}")

    def semantic_lookup(self, text_query: str) -> str:
        """Translates incoming alert signatures and pulls the closest matching runbook snippet."""
        if not os.path.exists(self.config.index_path):
            print("[Vector Engine Warning] Index file not found on disk. Executing standard fallback paths.")
            return "Standard Global Airtel Money SRE Framework Applies."
            
        # Read the stored index data file back into system memory
        index = faiss.read_index(self.config.index_path)
        
        # Encode the active query string into an embedding vector
        query_vector = self.embedder.encode([text_query])
        
        # Run a spatial Euclidean distance match to extract the best match index
        distances, indices = index.search(np.array(query_vector).astype("float32"), 1)
        matched_row_id = indices[0][0]
        
        if matched_row_id == -1:
            return "General System Resource Isolation Applied."
            
        return self.runbook_knowledge_base.get(matched_row_id, "General System Resource Isolation Applied.")

if __name__ == "__main__":
    # Provides command-line options for standard script execution paths
    parser = argparse.ArgumentParser(description="Airtel Vector Store Maintenance Harness")
    parser.add_argument("--mode", type=str, required=True, help="Execution target. Choice: 'ingest'")
    args = parser.parse_args()
    
    cfg_inst = PlatformConfig()
    engine = SREVectorEngine(cfg_inst)
    
    if args.mode == "ingest":
        engine.execute_ingestion()