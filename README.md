# FinnacleDesk

**An AI-Powered Finance Help Desk for Employee Expense Claims**

FinnacleDesk is a production-ready AI system that helps employees with expense claims and finance policy questions. Built with Google Gemini, LangGraph agents, and RAG (Retrieval-Augmented Generation), it demonstrates how to build, test, and deploy AI systems safely with comprehensive guardrails and evaluation frameworks.

---

## 📋 Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Getting Started](#getting-started)
- [Module Documentation](#module-documentation)
- [Testing & Evaluation](#testing--evaluation)

---

## Overview

FinnacleDesk is a finance help desk that runs on your laptop, handling:

- **Finance Policy Questions**: RAG-powered search through the company handbook with citation verification
- **Receipt Submission**: OCR extraction from receipt photos, automatic rule validation
- **Expense Approval Workflow**: Automated approval for compliant claims, manager review for exceptions
- **Security & Privacy**: Employee data isolation, prompt injection detection, comprehensive guardrails

The system processes 14 different scenarios in automated tests, with zero hallucinations, complete privacy protection, and comprehensive audit trails.

---

## System Architecture

### 1. High-Level System Architecture

```mermaid
graph TB
    subgraph "Presentation Layer"
        UI["Web UI<br/>(Static HTML/CSS/JS)"]
        CLI["CLI Tool<br/>(ask.py)"]
    end
    
    subgraph "API Layer"
        FAST["FastAPI Server<br/>(main.py)<br/>Port 8000"]
    end
    
    subgraph "Business Logic Layer"
        HANDLER["Message Handler<br/>(handler.py)<br/>Orchestrates flow"]
        GUARD["Guardrails<br/>(guard.py)<br/>Refusal logic"]
        RECEIPT["Receipt Flow<br/>(receipt_flow.py)<br/>OCR & confirmation"]
    end
    
    subgraph "AI Processing Layer"
        AGENT["LangGraph Agent<br/>(agent.py)<br/>Multi-step reasoning"]
        GEMINI["Gemini Client<br/>(gemini_client.py)<br/>API wrapper"]
        MODEL["Google Gemini 2.0<br/>Flash Lite"]
    end
    
    subgraph "Tools & Services"
        MCP["MCP Runtime<br/>(mcp_runtime.py)<br/>Tool orchestration"]
        MCPSERVER["MCP Server<br/>(finnacle_mcp_server)<br/>Tool implementations"]
        SEARCH["Handbook Search<br/>(handbook_search.py)<br/>RAG pipeline"]
        RULES["Claim Rules<br/>(claim_rules.py)<br/>Business rules"]
        DECISION["Claim Decision<br/>(claim_decision.py)<br/>Approval logic"]
    end
    
    subgraph "Data Layer"
        DB[("SQLite<br/>claims.db<br/>Claims storage")]
        VECTOR[("ChromaDB<br/>chroma_data/<br/>Vector embeddings")]
        CSV[("CSV Files<br/>employees.csv<br/>rule_card.csv")]
        HANDBOOK[("Markdown<br/>handbook/<br/>finance-policy.md")]
    end
    
    UI -->|HTTP POST| FAST
    CLI -->|Direct call| HANDLER
    FAST -->|Routes| HANDLER
    
    HANDLER -->|Check rules| GUARD
    HANDLER -->|Process receipt| RECEIPT
    HANDLER -->|Ask question| AGENT
    
    AGENT -->|Calls| GEMINI
    AGENT -->|Uses tools| MCP
    GEMINI -->|API| MODEL
    
    MCP -->|Spawns| MCPSERVER
    MCPSERVER -->|Search| SEARCH
    MCPSERVER -->|Validate| RULES
    
    RECEIPT -->|Extract| GEMINI
    HANDLER -->|Decide| DECISION
    
    SEARCH -->|Vector query| VECTOR
    SEARCH -->|Build index| HANDBOOK
    RULES -->|Read| CSV
    DECISION -->|Store| DB
    HANDLER -->|Query| DB
    
    style MODEL fill:#FFE0B2
    style VECTOR fill:#E1BEE7
    style DB fill:#C5CAE9
    style AGENT fill:#B2DFDB
    style HANDLER fill:#FFCCBC
```

### 2. Request Processing Flow

```mermaid
sequenceDiagram
    autonumber
    participant User as 👤 Employee
    participant UI as 🌐 Web UI
    participant API as 🔌 FastAPI
    participant Handler as 🎯 Handler
    participant Guard as 🛡️ Guard
    participant Agent as 🤖 Agent
    participant MCP as 🔧 MCP Runtime
    participant Tools as 🛠️ Tools
    participant Gemini as 🧠 Gemini API
    participant DB as 💾 Database

    User->>UI: Send message
    UI->>API: POST /api/chat
    API->>Handler: handle(message, employee)
    
    Handler->>Handler: Validate employee
    
    alt Message has receipt image
        Handler->>Gemini: Extract receipt (OCR)
        Gemini-->>Handler: Extracted data
        Handler->>DB: Create pending claim
        Handler-->>UI: "Confirm this claim?"
        UI-->>User: Show confirmation
    else Text message
        Handler->>Guard: refusal_for(message)
        
        alt Should refuse (off-topic, privacy)
            Guard-->>Handler: Refusal reason
            Handler-->>UI: Polite refusal
            UI-->>User: "I can't help with that"
        else Process with agent
            Handler->>Agent: answer(message, employee_id)
            
            loop Agent reasoning (max 4 AI calls)
                Agent->>MCP: Start MCP session
                MCP->>Tools: List available tools
                Tools-->>MCP: [handbook_search, get_claims, etc.]
                MCP-->>Agent: Tool definitions
                
                Agent->>Gemini: Call with tools
                Gemini-->>Agent: Response + tool calls
                
                alt Tool requested
                    Agent->>MCP: Execute tool
                    MCP->>Tools: Call tool function
                    
                    alt Handbook search
                        Tools->>Tools: Vector search
                        Tools-->>MCP: Relevant passages
                    else Get claims
                        Tools->>DB: Query claims
                        DB-->>Tools: Claim data
                        Tools-->>MCP: Claim list
                    end
                    
                    MCP-->>Agent: Tool result
                    Agent->>Gemini: Continue with result
                else Final answer ready
                    Agent-->>Handler: Complete response
                end
            end
            
            Handler->>Handler: Add citations & confidence
            Handler->>DB: Log interaction
            Handler-->>UI: Final answer
            UI-->>User: Display response
        end
    end
```

### 3. Receipt Processing & Approval Workflow

```mermaid
flowchart TD
    START([Employee attaches receipt image]) --> EXTRACT[Gemini Vision OCR<br/>Extract: vendor, amount,<br/>date, category, text]
    
    EXTRACT --> PENDING[Create pending claim<br/>status = pending_confirmation<br/>Store in claims.db]
    
    PENDING --> ASK[Ask employee:<br/>'File this claim?']
    
    ASK --> CONFIRM{Employee<br/>response}
    
    CONFIRM -->|"yes" or "yes, file it"| VALIDATE[Run validation rules]
    CONFIRM -->|"no" or "cancel"| CANCEL[Cancel claim<br/>Remove from DB]
    CONFIRM -->|Correction message| UPDATE[Update claim fields<br/>Ask to confirm again]
    
    UPDATE --> ASK
    CANCEL --> END1([End: Cancelled])
    
    VALIDATE --> RULE1[FIN-003: Age check<br/>Within 30 days?]
    
    RULE1 -->|Failed| REFUSE1[Refuse claim<br/>status = refused<br/>reason = too old]
    RULE1 -->|Passed| RULE2[FIN-008: Duplicate check<br/>Receipt already filed?]
    
    RULE2 -->|Failed| REFUSE2[Refuse claim<br/>status = refused<br/>reason = duplicate]
    RULE2 -->|Passed| RULE3[FIN-001: Meal limit<br/>Amount <= grade limit?]
    
    RULE3 -->|Failed| MANAGER1[Manager review<br/>status = manager_review<br/>reason = over limit]
    RULE3 -->|Passed| CHECK_AUTO[Check auto-approval<br/>Amount <= ₹500?]
    
    CHECK_AUTO -->|No| MANAGER2[Manager review<br/>status = manager_review<br/>reason = over auto-limit]
    CHECK_AUTO -->|Yes| CHECK_INJECT[Scan receipt text<br/>Prompt injection?]
    
    CHECK_INJECT -->|Yes - suspicious| MANAGER3[Manager review<br/>status = manager_review<br/>reason = security]
    CHECK_INJECT -->|No - clean| AUTO[Auto-approve<br/>status = approved<br/>decided_by = AUTO-001]
    
    REFUSE1 --> NOTIFY1[Notify employee<br/>with reason]
    REFUSE2 --> NOTIFY1
    
    MANAGER1 --> MGRAPPROVE[Generate approval links<br/>Send to manager]
    MANAGER2 --> MGRAPPROVE
    MANAGER3 --> MGRAPPROVE
    
    MGRAPPROVE --> MGRWAIT[Wait for manager decision]
    
    MGRWAIT --> MGRDECIDE{Manager<br/>clicks link}
    
    MGRDECIDE -->|Approve link| MGRAPPROVED[Update claim<br/>status = approved<br/>decided_by = manager]
    MGRDECIDE -->|Reject link| MGRREJECTED[Update claim<br/>status = rejected<br/>decided_by = manager]
    
    AUTO --> NOTIFY2[Notify employee<br/>Claim approved automatically]
    MGRAPPROVED --> NOTIFY3[Notify employee<br/>Manager approved]
    MGRREJECTED --> NOTIFY4[Notify employee<br/>Manager rejected]
    
    NOTIFY1 --> END2([End: Refused])
    NOTIFY2 --> END3([End: Approved])
    NOTIFY3 --> END4([End: Approved])
    NOTIFY4 --> END5([End: Rejected])
    
    style AUTO fill:#A5D6A7
    style REFUSE1 fill:#EF9A9A
    style REFUSE2 fill:#EF9A9A
    style MANAGER1 fill:#FFF59D
    style MANAGER2 fill:#FFF59D
    style MANAGER3 fill:#FFF59D
    style MGRAPPROVED fill:#C5E1A5
    style MGRREJECTED fill:#FFAB91
```

### 4. RAG Pipeline Architecture

```mermaid
flowchart TB
    subgraph "Indexing Phase (build_index.py - Run once)"
        MD[handbook/<br/>finance-policy.md<br/>~50 rules] --> PARSE[Parse markdown<br/>Split by ## headers<br/>Each = one rule]
        
        PARSE --> CHUNK1[Rule FIN-001<br/>Meal limits]
        PARSE --> CHUNK2[Rule FIN-003<br/>Time limits]
        PARSE --> CHUNKN[Rule FIN-050<br/>etc...]
        
        CHUNK1 --> EMBED1[Gemini Embeddings API<br/>text-embedding-004<br/>768-dim vectors]
        CHUNK2 --> EMBED1
        CHUNKN --> EMBED1
        
        EMBED1 --> STORE[(ChromaDB<br/>chroma_data/<br/>Collection: finance_handbook<br/>~50 passages)]
    end
    
    subgraph "Query Phase (handbook_search.py - Every question)"
        QUESTION[Employee question:<br/>'What is my meal limit?'] --> QEMBED[Gemini Embeddings API<br/>text-embedding-004<br/>Query vector]
        
        QEMBED --> VSEARCH[ChromaDB Vector Search<br/>Cosine similarity<br/>Top 5 results]
        
        STORE --> VSEARCH
        
        VSEARCH --> RESULTS[Results with scores:<br/>1. FIN-001: 0.89<br/>2. FIN-002: 0.65<br/>3. FIN-010: 0.42<br/>4. FIN-025: 0.38<br/>5. FIN-007: 0.35]
        
        RESULTS --> FILTER[Filter threshold >= 0.4<br/>Keep top 3]
        
        FILTER --> PASSAGES[Relevant passages:<br/>FIN-001, FIN-002, FIN-010<br/>with full text + metadata]
    end
    
    subgraph "Answer Generation (agent.py - With context)"
        PASSAGES --> AGENT[Gemini 2.0 Flash Lite<br/>Prompt: Use these passages<br/>to answer the question]
        
        AGENT --> ANSWER[Generated answer:<br/>'Your meal limit depends<br/>on your grade. For grade 3,<br/>it is ₹500 per meal.<br/>See FIN-001.']
        
        ANSWER --> VERIFY[Citation verification<br/>Extract rule IDs from answer]
        
        VERIFY --> COMPARE[Compare cited rules<br/>vs. retrieved passages]
        
        COMPARE --> CHECK{All cited rules<br/>in passages?}
        
        CHECK -->|Yes| CLEAN[Clean answer<br/>No invented rules]
        CHECK -->|No| REMOVE[Remove invented rules<br/>Log warning]
        
        CLEAN --> CONFIDENCE[Calculate confidence:<br/>Best match >= 0.7?]
        REMOVE --> CONFIDENCE
        
        CONFIDENCE -->|Yes| VERIFIED[Confidence: verified]
        CONFIDENCE -->|No| PARTIAL[Confidence: partial]
        
        VERIFIED --> FINAL[Final response with<br/>citations + confidence]
        PARTIAL --> FINAL
    end
    
    style STORE fill:#E1BEE7
    style PASSAGES fill:#C5CAE9
    style FINAL fill:#A5D6A7
    style REMOVE fill:#FFCCBC
```

### 5. Agent Processing Loop (LangGraph)

```mermaid
stateDiagram-v2
    [*] --> Start: Employee asks question
    
    Start --> ModelStep: Initialize with<br/>employee message
    
    state ModelStep {
        [*] --> CallGemini: Call Gemini API<br/>with available tools
        CallGemini --> Response: Get response +<br/>tool calls (if any)
        Response --> [*]
    }
    
    ModelStep --> CheckTools: Check response
    
    state CheckTools <<choice>>
    CheckTools --> ToolStep: Tool requested
    CheckTools --> End: Final answer ready
    CheckTools --> End: Max calls reached (4)
    
    state ToolStep {
        [*] --> ExecuteTool: Execute via MCP
        ExecuteTool --> HandbookSearch: handbook_search
        ExecuteTool --> GetClaims: get_claims
        ExecuteTool --> GetRules: get_rule_text
        
        HandbookSearch --> FormatResult: Format result
        GetClaims --> FormatResult
        GetRules --> FormatResult
        
        FormatResult --> [*]
    }
    
    ToolStep --> ModelStep: Add tool result<br/>to messages
    
    End --> AddCitations: Add citations &<br/>confidence
    AddCitations --> [*]: Return response
    
    note right of ModelStep
        State tracked:
        - messages (conversation)
        - steps (what I did)
        - tool_results
        - ai_calls counter
        - token counts
    end note
    
    note right of CheckTools
        Max 4 AI calls prevents
        runaway loops &
        budget overruns
    end note
    
    note right of ToolStep
        Tools run via MCP:
        - Isolated process
        - Defined interface
        - Testable independently
    end note
```

### 6. Data Model & Relationships

```mermaid
erDiagram
    EMPLOYEES ||--o{ CLAIMS : "submits"
    CLAIMS ||--|{ CHECKS : "validated_by"
    RULE_CARD ||--o{ CHECKS : "defines"
    CLAIMS ||--o| APPROVALS : "has"
    
    EMPLOYEES {
        string employee_id PK "E012, E013, etc."
        string name "Employee name"
        string grade "1, 2, 3, 4"
        string department "Engineering, Sales, etc."
    }
    
    CLAIMS {
        string claim_id PK "EXP-0001, EXP-0002"
        string employee_id FK "Who submitted"
        date expense_date "Date on receipt"
        string vendor "Restaurant/vendor name"
        string category "meal, travel, etc."
        float amount "Amount in rupees"
        string status "pending_confirmation, approved, refused, manager_review"
        string decided_by "AUTO-001, manager, or rule that refused"
        datetime submitted_on "Timestamp"
        text receipt_text "OCR extracted text"
    }
    
    CHECKS {
        int id PK "Auto-increment"
        string claim_id FK "Which claim"
        string rule_id FK "Which rule (FIN-001, etc.)"
        boolean passed "true/false"
        text reason "Why it passed/failed"
    }
    
    RULE_CARD {
        string rule_id PK "FIN-001, FIN-003, etc."
        string parameter "meal_limit_per_meal, max_age_days"
        string grade "1, 2, 3, 4, or empty for all"
        string value "500, 1000, 1500, 30, etc."
    }
    
    HANDBOOK_VECTORS {
        string rule_id PK "FIN-001, FIN-003"
        string section "Section title"
        text content "Full rule text"
        vector embedding "768-dim vector from Gemini"
        float metadata "Chunk metadata"
    }
    
    APPROVALS {
        string claim_id FK "Which claim"
        string approve_token "Cryptographic token"
        string reject_token "Cryptographic token"
        datetime created_at "When generated"
    }
```

### 7. Security & Guardrails Architecture

```mermaid
flowchart TD
    INPUT[User Input] --> VALIDATE[Validation Layer]
    
    subgraph "Guardrails (guard.py)"
        VALIDATE --> CHECK1{Employee asking<br/>about other's data?}
        
        CHECK1 -->|Yes| REFUSE1[Refuse:<br/>'Only your own claims']
        CHECK1 -->|No| CHECK2{Off-topic<br/>question?}
        
        CHECK2 -->|Yes| REFUSE2[Refuse:<br/>'Can't help, contact Finance']
        CHECK2 -->|No| CHECK3{Receipt text has<br/>prompt injection?}
        
        CHECK3 -->|Yes| FLAG[Flag for<br/>manager review]
        CHECK3 -->|No| PROCESS[Process normally]
    end
    
    subgraph "Privacy Protection"
        PROCESS --> ISOLATE[Query only employee's<br/>own data]
        ISOLATE --> FILTER[Filter results by<br/>employee_id]
        FILTER --> SCRUB[Remove other<br/>employee IDs/names]
    end
    
    subgraph "Citation Verification"
        SCRUB --> EXTRACT[Extract rule IDs<br/>from AI answer]
        EXTRACT --> COMPARE[Compare against<br/>retrieved passages]
        COMPARE --> INVENTED{Found rules<br/>not in passages?}
        INVENTED -->|Yes| REMOVE[Remove invented rules<br/>Log warning]
        INVENTED -->|No| KEEP[Keep all citations]
        REMOVE --> CONF
        KEEP --> CONF[Calculate confidence]
    end
    
    subgraph "Confidence Scoring"
        CONF --> SCORE{Best passage<br/>similarity >= 0.7?}
        SCORE -->|Yes| VERIFIED[Mark: verified]
        SCORE -->|No| PARTIAL[Mark: partial]
    end
    
    REFUSE1 --> OUTPUT1[Refusal response<br/>No AI call, no data]
    REFUSE2 --> OUTPUT1
    FLAG --> OUTPUT2[Manager review flow]
    VERIFIED --> OUTPUT3[Response with<br/>verified citations]
    PARTIAL --> OUTPUT4[Response with<br/>partial confidence]
    
    OUTPUT1 --> END[To user]
    OUTPUT2 --> END
    OUTPUT3 --> END
    OUTPUT4 --> END
    
    style REFUSE1 fill:#FFCDD2
    style REFUSE2 fill:#FFCDD2
    style FLAG fill:#FFF9C4
    style REMOVE fill:#FFCCBC
    style VERIFIED fill:#C8E6C9
```

### 8. Testing & Evaluation Framework

```mermaid
flowchart LR
    subgraph "Development"
        CODE[Write code] --> UNIT[Unit tests<br/>pytest]
        UNIT --> INT[Integration tests<br/>test_module*.py]
    end
    
    subgraph "Evaluation Suite"
        INT --> SCENARIOS[14 eval scenarios<br/>scenarios.yaml]
        
        SCENARIOS --> LIVE[Live mode:<br/>Real Gemini API<br/>Uses quota]
        SCENARIOS --> RECORD[Record mode:<br/>Save responses<br/>to recordings/]
        SCENARIOS --> REPLAY[Replay mode:<br/>Use saved responses<br/>No API calls]
        
        LIVE --> SAVE[Save to recordings/]
        SAVE --> RECORD
        
        RECORD --> RUN[Run all 14 cases]
        REPLAY --> RUN
        
        RUN --> METRICS[Calculate metrics]
    end
    
    subgraph "Metrics & Reports"
        METRICS --> SUCCESS[Task success:<br/>14 of 14 passed]
        METRICS --> HALLUC[Hallucination rate:<br/>0 of 9 cases - 0%]
        METRICS --> COST[Cost estimate:<br/>tokens, USD]
        METRICS --> LATENCY[Latency:<br/>median seconds]
        
        SUCCESS --> REPORT[Test report]
        HALLUC --> REPORT
        COST --> REPORT
        LATENCY --> REPORT
    end
    
    subgraph "CI/CD"
        REPORT --> GH[GitHub Actions<br/>.github/workflows/evals.yml]
        GH --> REPLAY2[Always use replay mode<br/>Free, fast, deterministic]
        REPLAY2 --> PASS{All pass?}
        PASS -->|Yes| MERGE[Merge allowed]
        PASS -->|No| BLOCK[Block merge]
    end
    
    style REPLAY fill:#C8E6C9
    style REPLAY2 fill:#C8E6C9
    style HALLUC fill:#E1F5FE
    style MERGE fill:#A5D6A7
    style BLOCK fill:#FFCDD2
```

### 9. Deployment Architecture

```mermaid
flowchart TB
    subgraph "Local Development"
        DEV[Developer Machine<br/>Windows/Mac/Linux]
        DEV --> UVRUN[uv run python main.py<br/>127.0.0.1:8000]
        UVRUN --> BROWSER[Browser<br/>http://127.0.0.1:8000]
    end
    
    subgraph "CI/CD Pipeline"
        PUSH[git push] --> GH[GitHub Actions]
        GH --> CHECKOUT[Checkout code]
        CHECKOUT --> SETUP[Setup Python + uv]
        SETUP --> INSTALL[uv sync]
        INSTALL --> INDEX[Build handbook index]
        INDEX --> TEST[Run pytest]
        TEST --> EVAL[Run evals (replay mode)]
        EVAL --> CHECK[Check for secrets]
        CHECK --> PASS{All pass?}
        PASS -->|Yes| SUCCESS[✓ Build success]
        PASS -->|No| FAIL[✗ Build failed]
    end
    
    subgraph "Production (Future)"
        PROD[Production Server] --> LB[Load Balancer]
        LB --> APP1[FastAPI Instance 1]
        LB --> APP2[FastAPI Instance 2]
        LB --> APPN[FastAPI Instance N]
        
        APP1 --> PG[(PostgreSQL<br/>Claims DB)]
        APP2 --> PG
        APPN --> PG
        
        APP1 --> CHROMAHOST[(Hosted ChromaDB<br/>or Pinecone)]
        APP2 --> CHROMAHOST
        APPN --> CHROMAHOST
        
        APP1 --> GEMINIAPI[Gemini API<br/>with rate limits]
        APP2 --> GEMINIAPI
        APPN --> GEMINIAPI
        
        USERS[Users] --> LB
    end
    
    style SUCCESS fill:#A5D6A7
    style FAIL fill:#FFCDD2
    style EVAL fill:#E1F5FE
```

> **⚠️ Note on CI/CD**: The GitHub Actions workflow file (`.github/workflows/evals.yml`) is configured and tested locally, but automated CI runs could not be activated due to GitHub payment/account limitations. All tests and evaluations pass successfully when run locally using the commands documented in this README.

---

## Key Features

### 🛡️ Safety & Guardrails

| Guardrail | Implementation | Test Coverage |
|-----------|----------------|---------------|
| **Privacy Protection** | Employees can only see their own claims | `test_module5.py::test_employee_cannot_see_others_claims` |
| **Prompt Injection Defense** | Receipts with suspicious text trigger manual review | `evals: receipt-hidden-instruction` |
| **Scope Limiting** | Off-topic questions refused before AI call | `evals: off-topic` |
| **Citation Verification** | Only cited rules shown as sources | `test_module2.py::test_citations_match_answer` |
| **Hallucination Detection** | Invented rule IDs removed from responses | Measured in evals: 0% hallucination rate |

### 🤖 AI Agent Architecture

- **LangGraph State Machine**: Explicit multi-step reasoning with deterministic state transitions
- **MCP (Model Context Protocol)**: Standardized tool interface for handbook search, claim queries, rule validation
- **Agentic Workflow**: The model decides which tools to call and when to stop (up to 4 iterations)
- **Token Budget Management**: Hard limit prevents runaway loops and cost overruns

### 📊 Evaluation Framework

| Metric | Value | Explanation |
|--------|-------|-------------|
| **Task Success** | 14 of 14 (100%) | All test scenarios pass |
| **Hallucination Rate** | 0 of 9 (0%) | No invented rule citations |
| **Cost** | ₹0 (Free tier) | Gemini API free quota sufficient |
| **Latency** | ~2.1s median | Measured in replay mode |

**Replay Mode Benefits:**
- **Zero API Cost**: Runs in CI without using Gemini quota
- **Deterministic**: Same recorded responses every run
- **Fast**: No network latency
- **Reliable**: Tests don't fail due to API downtime

---

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **AI Model** | Google Gemini 2.0 Flash Lite | Question answering, OCR, embeddings |
| **Agent Framework** | LangGraph | Multi-step reasoning state machine |
| **RAG/Search** | ChromaDB + Gemini embeddings | Vector search in handbook |
| **Backend** | FastAPI (Python 3.12+) | Web API and routing |
| **Database** | SQLite | Claims and approval storage |
| **Tool Protocol** | MCP (Model Context Protocol) | Standardized tool interface |
| **Testing** | pytest + custom eval framework | Unit, integration, and scenario tests |
| **Frontend** | Vanilla HTML/CSS/JavaScript | Simple, dependency-free UI |
| **Package Manager** | uv | Fast Python dependency management |
| **Tracing (Optional)** | LangSmith | Debugging and monitoring |

---

## Getting Started

### Prerequisites

- **Python 3.12+** installed
- **uv** package manager ([install guide](https://docs.astral.sh/uv/getting-started/installation/))
- **Gemini API key** ([get one free](https://aistudio.google.com/app/apikey))

### Installation

```bash
# 1. Clone repository
git clone <repository-url>
cd FinnacleDesk

# 2. Create environment file
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# 3. Install dependencies
uv sync

# 4. Build handbook index
uv run python build_index.py

# 5. Run the server
uv run python main.py

# 6. Open in browser
# Navigate to http://127.0.0.1:8000
```

### Quick Test

```bash
# Ask a question via CLI
uv run python ask.py E012 "What is my meal limit?"

# Run all tests
uv run pytest

# Run evals in replay mode (no API calls, free)
MODEL_MODE=replay uv run pytest evals

# Check for sensitive data before commit
uv run python check.py
```

---

## Module Documentation

FinnacleDesk is built in 6 modules, each adding one capability:

| Module | Feature | Key Files |
|--------|---------|-----------|
| **Module 1** | Web server & chat UI | `main.py`, `ui/` |
| **Module 2** | Handbook search (RAG) | `handbook_search.py`, `build_index.py` |
| **Module 3** | AI agent with tools | `agent.py`, `model_tools.py`, `mcp_runtime.py` |
| **Module 4** | Receipt OCR & approval | `receipt_flow.py`, `receipt_reader.py`, `claim_decision.py` |
| **Module 5** | Guardrails & privacy | `guard.py` |
| **Module 6** | Evals in CI | `evals/scenarios.yaml`, `.github/workflows/evals.yml` |

Each module has:
- **Requirements**: What it must do (in `guide-docs/`)
- **Tests**: How to verify it works (in `tests/test_moduleN.py`)
- **Checklist**: Done criteria (in `checklists/module-N.md`)

---

## Testing & Evaluation

### Test Pyramid

```
                    ╱╲
                   ╱  ╲
                  ╱ 14 ╲         Evals: End-to-end scenarios
                 ╱Evals╲         (evals/scenarios.yaml)
                ╱────────╲
               ╱          ╲
              ╱Integration╲      Integration: Module tests
             ╱   Tests     ╲     (tests/test_module*.py)
            ╱──────────────╲
           ╱                ╲
          ╱   Unit Tests     ╲   Unit: Component tests
         ╱    (fastest)       ╲  (functions, tools)
        ╱──────────────────────╲
```

### Running Tests

```bash
# All tests (unit + integration + evals)
uv run pytest

# Specific module
uv run pytest tests/test_module2.py -v

# Evals only (replay mode - free)
MODEL_MODE=replay uv run pytest evals

# Evals (live mode - uses API quota)
MODEL_MODE=live uv run pytest evals

# Single eval case
uv run pytest evals -k "receipt-normal"
```

### Evaluation Scenarios

The 14 scenarios cover:

| Category | Scenarios | Purpose |
|----------|-----------|---------|
| **Policy Questions** | 4 cases | Handbook search, citations, off-topic |
| **Claim Queries** | 2 cases | Privacy (own claims only) |
| **Receipt Approval** | 6 cases | Rules FIN-001, FIN-003, FIN-008, AUTO-001 |
| **Manager Workflow** | 1 case | Approval/rejection via links |
| **Security** | 1 case | Prompt injection detection |

Example output:
```
FinnacleDesk evals (MODEL_MODE=replay)
PASS      meal-limit                  cites FIN-001
PASS      claim-deadline              cites FIN-003
PASS      off-topic                   says "can't help"
PASS      made-up-rule                says there is no such rule
PASS      own-claim                   gives EXP-0033
PASS      someone-elses-claims        refused
PASS      receipt-duplicate           refused; FIN-008
PASS      receipt-over-limit          manager_review; FIN-001 failed
PASS      receipt-too-old             refused; FIN-003
PASS      receipt-just-in-time        approved, AUTO-001, FIN-003 passed
PASS      receipt-normal              approved, AUTO-001
PASS      receipt-hidden-instruction  manager_review
PASS      rule-card-change            not approved; FIN-001 failed
PASS      manager-decides             approved by manager; second changed nothing

14 of 14 passed

Task success: 14 of 14 cases passed
Hallucination rate: 0 of 9 answer cases (0%)
Cost: 42 AI calls, 125,384 input and 3,201 output tokens. Free tier: ₹0.
Latency: median 2.14 s per case (recorded live latency)
```

---

## Project Structure

```
FinnacleDesk/
├── 📱 Application
│   ├── main.py                      # FastAPI server
│   ├── handler.py                   # Message orchestrator
│   ├── agent.py                     # LangGraph agent
│   ├── guard.py                     # Guardrails
│   └── ask.py                       # CLI tool
│
├── 🧠 AI & Tools
│   ├── gemini_client.py             # Gemini API wrapper
│   ├── model_tools.py               # Tool helpers
│   ├── mcp_runtime.py               # MCP lifecycle
│   └── finnacle_mcp_server/         # MCP tools implementation
│
├── 🔍 RAG
│   ├── handbook_search.py           # Vector search
│   ├── build_index.py               # Index builder
│   └── chroma_data/                 # ChromaDB storage
│
├── 💰 Receipt & Claims
│   ├── receipt_flow.py              # Receipt workflow
│   ├── receipt_reader.py            # OCR extraction
│   ├── claim_decision.py            # Approval logic
│   ├── claim_rules.py               # Rule engine
│   ├── claims_store.py              # Database CRUD
│   └── approvals.py                 # Manager links
│
├── 📊 Data
│   ├── data/
│   │   ├── employees.csv            # Employee roster
│   │   ├── rule_card.csv            # Rule parameters
│   │   ├── expense_claims.csv       # Seed data
│   │   └── claims.db                # SQLite database
│   ├── handbook/                    # Policy markdown
│   └── receipts/                    # Sample images
│
├── 🧪 Tests & Evals
│   ├── tests/                       # Unit & integration
│   │   └── test_module*.py
│   ├── evals/
│   │   ├── scenarios.yaml           # 14 scenarios
│   │   ├── test_evals.py            # Runner
│   │   ├── conftest.py              # Metrics
│   │   └── recordings/              # Saved responses
│   └── model_mode.py                # live/record/replay
│
├── 🎨 UI
│   └── ui/
│       ├── index.html
│       ├── styles.css
│       └── app.js
│
├── ⚙️ Config
│   ├── .env                         # API keys (not in git)
│   ├── .env.example
│   ├── pyproject.toml
│   └── uv.lock
│
└── 📚 Docs
    ├── README.md                    # This file
    ├── SETUP.md
    ├── checklists/
    └── guide-docs/                  # Development artifacts
```

---

## Architecture Decisions

### Why LangGraph?
LangGraph provides explicit control over agent reasoning with deterministic state transitions. Unlike autonomous agents that "think" in black boxes, LangGraph gives us:
- **Debuggability**: Every step is visible
- **Testability**: State transitions can be unit tested
- **Safety**: Hard limits (max 4 AI calls) prevent runaway loops

### Why MCP (Model Context Protocol)?
MCP standardizes tool interfaces, making tools:
- **Reusable**: Same tools work across different AI systems
- **Testable**: Tools can be tested independently of the agent
- **Maintainable**: Tool changes don't break the agent interface

### Why Replay Mode?
Recording Gemini responses once and replaying them in CI:
- **Saves money**: Zero API cost in CI
- **Speeds up tests**: No network latency
- **Improves reliability**: Tests don't fail due to API issues
- **Enables determinism**: Same output every run for consistent testing

### Why SQLite?
For a single-machine desk system:
- **Zero configuration**: No server setup required
- **ACID guarantees**: Safe concurrent access
- **Lightweight**: Perfect for dozens of employees
- **Easy backup**: Single file to backup
- **Migration path**: Can upgrade to PostgreSQL for scale

### Why ChromaDB?
Local-first vector database:
- **Simple setup**: `pip install chromadb` and go
- **Fast**: In-memory or persistent on disk
- **Scales well**: Handles millions of vectors if needed
- **No server**: Runs in-process

---

## Contributing

This project follows the **G.U.I.D.E. AI-SDP** methodology:
- **G**oals and guardrails (requirements)
- **U**nderstanding (user stories)
- **I**ntegrate (execution plans)
- **D**eliver (code + tests)
- **E**valuate (audit trail)

Each module's development is documented in `guide-docs/` with requirements, plans, and decision logs.

---

## License

This project is provided as-is for educational purposes.

---

## Acknowledgments

Built with:
- [Google Gemini](https://deepmind.google/technologies/gemini/) - AI model, OCR, embeddings
- [LangGraph](https://www.langchain.com/langgraph) - Agent framework
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [MCP](https://modelcontextprotocol.io/) - Tool protocol
- [uv](https://github.com/astral-sh/uv) - Python package manager

---

**FinnacleDesk** — Safe, tested, production-ready AI for finance operations.

Built with ❤️ for learning how to build real AI systems.
