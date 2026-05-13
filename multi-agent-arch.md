```mermaid
flowchart TD
    %% Styling Definitions
    classDef user fill:#1e1e1e,stroke:#fff,stroke-width:2px,color:#fff;
    classDef orchestrator fill:#4285F4,stroke:#000,stroke-width:2px,color:#fff;
    classDef agent fill:#E8F0FE,stroke:#1967D2,stroke-width:2px,color:#000;
    classDef tool fill:#FCE8E6,stroke:#C5221F,stroke-width:2px,stroke-dasharray: 5 5,color:#000;
    classDef state fill:#E6F4EA,stroke:#137333,stroke-width:2px,color:#000;
    classDef db fill:#FEF7E0,stroke:#B06000,stroke-width:2px,color:#000;

    User(("User Query")):::user

    subgraph ADK_Arch ["Google ADK Multi-Agent Architecture"]
        Orchestrator{"Regulation Orchestrator<br/>(Manager / Dispatcher)"}:::orchestrator
        State[("ADK Shared Session State<br/>(Memory / Context)")]:::state
        
        subgraph Research_Layer ["Parallel Document Research Layer"]
            Domestic["Domestic Law Agent<br/>(Docs 1 & 2: UU & Permen)"]:::agent
            Technical["Technical Compliance Agent<br/>(Doc 3: TKDN & Specs)"]:::agent
            CrossBorder["Cross-Border Policy Agent<br/>(Doc 4: Int. Treaties)"]:::agent
        end
        
        subgraph Logic_Layer ["Sequential Business Logic Layer"]
            Assessor["Enterprise Impact Assessor<br/>(Mapping & Gap Analysis)"]:::agent
        end
    end

    subgraph Data_Tools ["External Tools & Data Sources"]
        RAG[/"Vertex AI Search Tool"/]:::tool
        InternalDB[("Internal Legal Vector DB<br/>(PDFs: UU, Permen, LKPP)")]:::db
        
        WebSearch[/"ADK Google Search Tool"/]:::tool
        LiveWeb(("Live Internet")):::db
        
        MCP[/"MCP Client Tool"/]:::tool
        EnterpriseDB[("Enterprise DB<br/>(SAP, BigQuery ERP)")]:::db
        
        Sandbox[/"AgentEngine Sandbox<br/>(Python Code Executor)"/]:::tool
    end

    %% Workflow Connections
    User -->|1. Triggers System| Orchestrator
    
    %% Orchestrator routing
    Orchestrator -->|2. Delegates Policy Tasks| Domestic
    Orchestrator -->|2. Delegates Policy Tasks| Technical
    Orchestrator -->|2. Delegates Policy Tasks| CrossBorder

    %% Agent to Tool Mapping
    Domestic -.->|Accesses Tool| RAG
    Technical -.->|Accesses Tool| RAG
    RAG -.->|Queries| InternalDB

    CrossBorder -.->|Accesses Tool| WebSearch
    WebSearch -.->|Queries| LiveWeb

    %% State Writing
    Domestic -->|3. Writes Context| State
    Technical -->|3. Writes Context| State
    CrossBorder -->|3. Writes Context| State

    %% Orchestrator triggers assessor
    Orchestrator -->|4. Triggers Calculation| Assessor
    State -->|5. Reads Gathered Law Contexts| Assessor

    %% Assessor to Tool Mapping
    Assessor -.->|Accesses Tool| MCP
    MCP -.->|Queries Pipeline Data| EnterpriseDB
    
    Assessor -.->|Accesses Tool| Sandbox
    Sandbox -.-> Sandbox
    Sandbox -.->|Runs Math / Gap Analysis| Sandbox

    %% Final Synthesis
    Assessor -->|6. Writes Impact Metrics| State
    State -->|7. Reads Final Context| Orchestrator
    
    Orchestrator -->|8. Synthesizes & Formats| Output(("Structured Final Impact Report<br/>(Terstruktur & Terukur)")):::user
```