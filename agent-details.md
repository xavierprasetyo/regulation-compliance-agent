# Industrial Regulation Mapping: Multi-Agent Architecture

This document outlines the multi-agent system designed for the "Industrial Regulation" project. The architecture follows the **Coordinator Pattern**, leveraging the Google ADK (Agent Development Kit) to orchestrate specialized agents for legal research, technical compliance, and business impact assessment.

---

## 🏛️ 1. Multi-Agent Architecture (The Coordinator Pattern)

In this framework, a central **Regulation Orchestrator** acts as the dispatcher. It receives user queries, delegates tasks to specialized worker sub-agents, and synthesizes findings. State is shared across all agents via the ADK `session.state`.

### The Agent Roster & Responsibilities

| Agent Emoji | Agent Name | Role | Core Responsibility |
| :--- | :--- | :--- | :--- |
| 👔 | **Regulation Orchestrator** | The Dispatcher | Analyzes prompts, determines document domains, triggers sub-agents, and synthesizes final reports. |
| ⚖️ | **Domestic Law Agent** | National Policies | Ingests and interprets dense laws (UU SOE, UU Telekomunikasi) to extract mandates and sanctions. |
| ⚙️ | **Technical Compliance Agent** | Technical Regulations | Extracts granular numerical thresholds (e.g., "Minimum TKDN 40%") and safety parameters. |
| 🌍 | **Cross-Border Policy Agent** | International Treaties | Analyzes international regulations (WTO, ISO, ITRs) and identifies local alignment or conflicts. |
| 🏢 | **Enterprise Impact Assessor** | Business Logic Engine | **The Core Engine.** Maps legal requirements to operational data and calculates mathematical/financial impacts. |

---

## 🛠️ 2. Required Tools (Google ADK Ecosystem)

To enable action and calculation, agents are equipped with the following ADK-compatible tools:

> [!TIP]
> **Interoperability:** All tools are designed to work within the ADK environment, ensuring seamless data flow between retrieval and execution.

### 🔍 Research & Retrieval
*   **Vertex AI Search Tool (RAG):** Used by legal agents to semantically search internal vector databases containing thousands of PDFs (Undang-Undang, Permen, LKPP).
*   **ADK `google_search` Tool:** Used by the Cross-Border Agent to query live web updates for international treaties and ISO standard revisions.

### 📊 Data & Execution
*   **Model Context Protocol (MCP) Client Tool:** A secure connector for the Enterprise Impact Assessor to fetch live data from internal databases (BigQuery, SAP) regarding procurement or supply chains.
*   **ADK `AgentEngineSandboxCodeExecutor`:** A native Python interpreter. This allows the Impact Assessor to calculate the "Terukur" (measurable) impact (e.g., calculating compliance gaps mathematically).

---

## 🔄 3. Step-by-Step Workflow Execution

### Scenario Query:
> *"Map the impact of the latest Ministry of Industry TKDN regulation and ISO Smart City security standards on Acme Corp's infrastructure procurement pipeline."*

1.  **Intent Routing (Orchestrator):** Analyzes the query and delegates research to the **Technical Agent** (for TKDN) and **Cross-Border Agent** (for ISO).
2.  **Parallel Extraction:**
    *   **Technical Agent:** Uses Vertex AI Search to extract "Network hardware requires 40% TKDN" $\rightarrow$ `technical_context`.
    *   **Cross-Border Agent:** Uses `google_search` to extract "Smart City networks require AES-256 encryption" $\rightarrow$ `international_context`.
3.  **Measurable Impact Mapping (Enterprise Assessor):**
    *   Reads extracted contexts from session state.
    *   Uses **MCP Tool** to query Acme Corp database: *"Acme Corp's current pipeline has 30% local components."*
    *   Uses **Code Executor** to calculate the metric: `40% (required) - 30% (current) = 10% deficit`.
4.  **Synthesis:** The Assessor saves risks to state. The Orchestrator formats this into a high-fidelity report or dashboard markdown.

---

## 🗺️ System Architecture Diagram

```mermaid
graph TD
    User([User Query]) --> Orchestrator{Regulation Orchestrator}
    
    subgraph Agents
        LawAgent[Domestic Law Agent]
        TechAgent[Technical Compliance Agent]
        IntAgent[Cross-Border Policy Agent]
        Assessor[Enterprise Impact Assessor]
    end
    Orchestrator --> LawAgent
    Orchestrator --> TechAgent
    Orchestrator --> IntAgent
    Orchestrator --> Assessor

    subgraph Tools
        VSearch[Vertex AI Search]
        GSearch[Google Search]
        MCP[MCP Client]
        CodeExec[Python Code Executor]
    end
    LawAgent --> VSearch
    TechAgent --> VSearch
    IntAgent --> GSearch
    Assessor --> MCP
    Assessor --> CodeExec

    VSearch -.-> State[(ADK Session State)]
    GSearch -.-> State
    MCP -.-> State
    CodeExec -.-> State
    
    State --> Orchestrator
    Orchestrator --> Report[Final Structured Report]
```
