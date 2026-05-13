import os
import sys
import warnings
import vertexai
from google.cloud import storage
from vertexai.agent_engines import AgentEngine
from vertexai.agent_engines import AdkApp

# --- Configuration ---
REGION = os.environ.get("GOOGLE_CLOUD_REGION", "us-central1")
PROJECT = os.environ.get("GOOGLE_CLOUD_PROJECT", "your-project-id")
AGENT_NAME = "industry_regulation_analyst"

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from industrial_regulation_agent.agent import root_agent 
deployed_app = AdkApp(agent=root_agent)

def ensure_bucket_exists(project_id: str, region: str):
    """Checks if the base staging bucket exists, creates it if not."""
    storage_client = storage.Client(project=project_id)
    bucket = storage_client.bucket(project_id)
    
    if not bucket.exists():
        print(f"Base bucket not found. Creating 'gs://{project_id}' in region '{region}'...")
        try:
            storage_client.create_bucket(project_id, location=region)
            print("Bucket created successfully.")
        except Exception as e:
            print(f"Error creating bucket: {e}")
            sys.exit(1)

def main():
    warnings.filterwarnings("ignore")
    
    ensure_bucket_exists(project_id=PROJECT, region=REGION)
    
    # ✅ FIX: Use ONLY the root bucket name. 
    # Vertex AI will automatically create its own staging directories inside this bucket.
    staging_bucket_uri = f"gs://{PROJECT}"

    print(f"\nInitializing Vertex AI using staging URI: {staging_bucket_uri}")

    try:
        vertexai.init(project=PROJECT, location=REGION, staging_bucket=staging_bucket_uri)
    except Exception as e:
        print(f"Error initializing Vertex AI: {e}")
        sys.exit(1)

    existing_engine = None
    try:
        engines = AgentEngine.list()
        for e in engines:
            if e.display_name == AGENT_NAME:
                existing_engine = e
                break
    except Exception as e:
        print(f"Could not list engines or none found: {e}")

    requirements = [
        "google-genai>=1.75.0",
        "google-adk>=1.32.0",
        "google-cloud-discoveryengine>=0.13.12,<0.14.0",
        "google-cloud-storage>=3.10.1",
        "google-cloud-aiplatform[adk,agent_engines]>=1.150.0", 
    ]

    local_packages = ["./industrial_regulation_agent"]

    env_vars = {
        "GOOGLE_CLOUD_AGENT_ENGINE_ENABLE_TELEMETRY": "true",
        "OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT": "true"
    }
    try:
        if existing_engine:
            engine_id = existing_engine.resource_name.split('/')[-1]
            print(f"Found existing Agent Engine '{AGENT_NAME}' (ID: {engine_id}). Updating deployment...")
            
            existing_engine.update(
                agent_engine=deployed_app,
                requirements=requirements,
                extra_packages=local_packages,
                env_vars=env_vars
            )
            print("Update completed successfully! (Note: Env vars remain unchanged from creation).")
            
        else:
            print(f"Agent Engine '{AGENT_NAME}' not found. Creating a new one...")
            
            remote_agent = AgentEngine.create(
                agent_engine=deployed_app,
                display_name=AGENT_NAME,
                requirements=requirements,
                extra_packages=local_packages,
                env_vars=env_vars
            )
            print(f"Deployment completed successfully! Endpoint: {remote_agent.resource_name}")
            
    except Exception as e:
        print(f"Deployment failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()