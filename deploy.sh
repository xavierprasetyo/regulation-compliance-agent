# Exit on any error
set -e

# Configuration

REGION="${GOOGLE_CLOUD_REGION:-us-central1}"
PROJECT="${GOOGLE_CLOUD_PROJECT:-your-project-id}"
AGENT_NAME="industry_regulation_analyst"

echo "Checking if Agent Engine '$AGENT_NAME' exists..."

# Python script to get the ID of the Reasoning Engine if it exists
GET_ID_SCRIPT=$(cat <<EOF
import warnings
warnings.filterwarnings("ignore")
from google.cloud import aiplatform
from vertexai.preview.reasoning_engines import ReasoningEngine
import sys

try:
    aiplatform.init(project='$PROJECT', location='$REGION')
    engines = ReasoningEngine.list()
    for e in engines:
        if e.display_name == '$AGENT_NAME':
            print(e.resource_name.split('/')[-1])
            sys.exit(0)
except Exception as e:
    pass
EOF
)

AGENT_ENGINE_ID=$(python3 -c "$GET_ID_SCRIPT")

if [ -n "$AGENT_ENGINE_ID" ]; then
    echo "Found existing Agent Engine with ID: $AGENT_ENGINE_ID. Updating deployment..."
    ADK_FLAGS="--agent_engine_id $AGENT_ENGINE_ID"
else
    echo "Agent Engine '$AGENT_NAME' not found. Creating a new one..."
    ADK_FLAGS=""
fi

echo "Deploying Industrial Regulation Agent to Agent Engine..."

# Run the ADK deployment
adk deploy agent_engine industrial_regulation_agent \
    --region "$REGION" \
    --project "$PROJECT" \
    --display_name "$AGENT_NAME" \
    --otel_to_cloud \
    --trace_to_cloud \
    $ADK_FLAGS