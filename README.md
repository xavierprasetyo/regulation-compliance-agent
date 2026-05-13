# Industrial Regulation Multi-Agent System

This project contains a multi-agent system built with the Google Agent Development Kit (ADK). The system coordinates multiple specialized AI agents (using `gemini-3.1-pro-preview`) to fetch and calculate enterprise compliance metrics using both internal SOE sources and external regulations.

## 📁 System Architecture

The core architecture follows a Coordinator Pattern:
- **Regulation Orchestrator**: The dispatcher (`root_agent`).
- **Domestic Law Agent**: Interprets national policies (UU & Permen).
- **Technical Compliance Agent**: Extracts numerical thresholds (e.g., TKDN).
- **Cross-Border Policy Agent**: Analyzes international standards.
- **Enterprise Impact Assessor**: Connects to MCP and uses Python Sandboxes to calculate compliance gaps.

## 🚀 Setup & Installation

**Prerequisites:**
- Python 3.10+
- Access to a Google Cloud Project with the Vertex AI API enabled and access to to Gemini models.

**1. Create a Python Virtual Environment**
It is highly recommended to run the agent inside a virtual environment to prevent package conflicts.
```bash
python3 -m venv venv
source venv/bin/activate
```

**2. Install Dependencies**
```bash
pip install -r requirements.txt
```

**3. Setup Vector Database (Vertex AI Search)**
Upload the sample regulations documents to Google Cloud Storage:
```bash
python rag/upload_docs.py
```

**4. Create a Vertex Search App**
Create a Vertex Search app with layout parser and Gemini enhancement with the bucket from step 3.

> **Optional alternative:**
> You can also create a Vertex search app by running the python script. This script will create a less-performant search datastore for the agent.
> ```bash
> python rag/create_vertex_search_app.py
> ```

**5. Update Agent Tools**
Update `industrial_regulation_agent/custom_tools.py` for Vertex AI Search variables.

**6. Test the agent using ADK CLI**
```bash
adk web
```

**7. Deploy Agent Engine**

Run the deploy script:
```bash
python deploy.py
```

> **Fallback:**
> If you encounter any error while deploying, fallback to the bash script:
> ```bash
> ./deploy.sh
> ```

**8. Grant Agent Engine Service Account**

Agent Engine Service Account need IAM permission to access the vertex search datastore.
```bash
./grant_ae_iam.sh
```
