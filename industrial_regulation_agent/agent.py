import os
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

os.environ["GOOGLE_CLOUD_LOCATION"] = "global"

os.environ["OTEL_TO_CLOUD"] = "true"
os.environ["TRACE_TO_CLOUD"] = "true"
os.environ["GOOGLE_CLOUD_AGENT_ENGINE_ENABLE_TELEMETRY"] = "true"
os.environ["OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"] = "true"

from google.adk.agents import LlmAgent
from google.adk.tools import google_search
from google import genai
from google.adk.models import google_llm
from google.genai.types import HttpOptions

# Import custom RAG and MCP tools
from .custom_tools import vertex_ai_search, enterprise_database_mcp, python_code_executor
from .prompts import domestic_agent_prompts, technical_agent_prompts, cross_border_agent_prompts, impact_assessor_prompts, orchestrator_prompts


# --- NEW: Lazy Model Subclass ---
class PriorityGemini(google_llm.Gemini):
    """Custom model class to lazily inject the GenAI client with headers."""
    
    @property
    def api_client(self):
        # We use getattr to safely check if our internal client exists yet.
        # If it doesn't, we build it! This ONLY happens when the agent runs in the cloud.
        if not getattr(self, "_lazy_client", None):
            self._lazy_client = genai.Client(
                vertexai=True, 
                project=os.environ.get("GOOGLE_CLOUD_PROJECT"), 
                location="global",
                http_options=HttpOptions(
                    timeout=180000,
                    api_version="v1",
                    headers={
                        "X-Vertex-AI-LLM-Shared-Request-Type": "priority"
                    }
                )
            )
        return self._lazy_client
        
    @api_client.setter
    def api_client(self, value):
        # This setter handles if the ADK base class tries to clear or set the client internally
        self._lazy_client = value
# --------------------------------


# Initialize using your custom class instead of the standard google_llm.Gemini
gemini_model = PriorityGemini(model="gemini-3.1-pro-preview")

domestic_agent = LlmAgent(
    name="DomesticLawAgent",
    model=gemini_model, 
    instruction=domestic_agent_prompts,
    tools=[vertex_ai_search, google_search],
    output_key="domestic_context" 
)

technical_agent = LlmAgent(
    name="TechnicalComplianceAgent",
    model=gemini_model,
    instruction=technical_agent_prompts,
    tools=[vertex_ai_search, google_search],
    output_key="technical_context"
)

cross_border_agent = LlmAgent(
    name="CrossBorderAgent",
    model=gemini_model,
    instruction=cross_border_agent_prompts,
    tools=[google_search],
    output_key="international_context"
)

impact_assessor = LlmAgent(
    name="EnterpriseImpactAssessor",
    model=gemini_model,
    instruction=impact_assessor_prompts,
    tools=[enterprise_database_mcp, python_code_executor],
    output_key="impact_metrics"
)

root_agent = LlmAgent(
    name="RegulationOrchestrator",
    model=gemini_model,
    description="Routes user queries to specialized sub-agents and synthesizes legal contexts and quantitative risks into a structured executive dashboard.",
    instruction=orchestrator_prompts,
    sub_agents=[domestic_agent, technical_agent, cross_border_agent, impact_assessor]
)