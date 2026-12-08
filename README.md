# DataPilot — AI-Assisted Dataset Discovery

> **"You don't have to know what to ask. DataPilot investigates the dataset and surfaces what is worth noticing."**

DataPilot is an analytical platform designed to solve the **cold-start problem of dataset exploration**. In traditional data workflows or generic "chat-with-CSV" tools, the user is required to already know what hypotheses to test or what queries to formulate. 

DataPilot flips this dynamic: upon receiving a tabular CSV dataset, its deterministic statistical engine autonomously scans across relationships, distributions, subgroup variances, cyclical patterns, factor interactions, and data quality anomalies. The AI reasoning layer then ranks and synthesizes the mathematical findings into concise, actionable explanations with explicit analytical cautions.

---

## 🏛 Architecture & Workflow

```mermaid
flowchart TD
    A["CSV Dataset Upload"] --> B["Data Ingestion & Multi-Encoding Parser"]
    B --> C["Feature Profiling & Classification\n(Numeric, Categorical, Temporal)"]
    
    subgraph Engine["Deterministic Discovery Engine (Python / Pandas / NumPy)"]
        C --> D1["Pairwise Correlations\n(Pearson r, Fisher z-transform p-values)"]
        C --> D2["Subgroup Divergence\n(Group deviations >= 20% vs population mean)"]
        C --> D3["Category × Numeric Outcome Spread"]
        C --> D4["Temporal Cycle Analysis\n(Hour, Day of Week, Month peak/trough)"]
        C --> D5["Factor Interactions\n(Non-additive cell residual variance)"]
        C --> D6["Data Quality & Anomaly Screening\n(Missingness, zero-variance, duplicates, 3x IQR outliers)"]
    end

    D1 & D2 & D3 & D4 & D5 & D6 --> E["Deterministic Ranking & Diversity Interleaving"]
    E --> F["Top Candidate Findings Pool"]
    
    subgraph Reasoning["AI Reasoning & Synthesis Layer (Google Gemini / Gemma)"]
        F --> G["Candidate-ID Validation & Ranking"]
        G --> H["Natural Language Synthesis\n(Strict no-causation enforcement & analytical cautions)"]
        G -. Fallback on failure .-> I["Deterministic Fallback Engine"]
    end

    H & I --> J["Discovery Report UI"]
    
    subgraph UI["Light-First Analytical Interface (React 19 + TypeScript + Vite)"]
        J --> K1["Summary Metrics Strip"]
        J --> K2["Category Filter Bar"]
        J --> K3["High-Density Discovery Cards"]
        K3 --> L1["Calculated by DataPilot (Statistical Proof)"]
        K3 --> L2["Explained by AI (Narrative Meaning)"]
        K3 --> L3["Analytical Caution (Confounders & Limits)"]
        K3 --> L4["Expandable Technical Evidence (Key-Values & Raw JSON)"]
    end
```

---

## 🔬 Core Capabilities

### 1. Questionless Statistical Discovery
DataPilot runs an autonomous analytical sweep across six dedicated categories:
- **Numerical Relationships (`correlation`)**: Tests pairwise Pearson coefficients, calculates exact Fisher $z$-transform two-tailed $p$-values, drops constant variables, and eliminates reciprocal pair duplicates ($A \leftrightarrow B$ and $B \leftrightarrow A$).
- **Group Differences (`group_difference`)**: Identifies categorical segments whose outcome metric deviates by $\ge 20\%$ from the overall population baseline while enforcing minimum group size thresholds.
- **Category $\times$ Numeric Divergence (`category_numeric`)**: Measures total metric spread across multi-class factors relative to population standard deviation ($\sigma$).
- **Temporal Patterns (`time_pattern`)**: Extracts cyclical rhythms across hours of the day, days of the week, and months, identifying peak and trough intervals.
- **Factor Interactions (`interaction`)**: Detects two-way factor pairs exhibiting non-additive combined influences on numerical outcomes using cell-residual variance.
- **Data Quality & Anomalies (`data_quality`)**: Audits features with high missingness ($\ge 25\%$), constant columns carrying zero variance, 100% duplicate features, and extreme statistical outliers ($> 3\times$ IQR).

### 2. Core Trust Architecture: Separation of Evidence and Interpretation
A foundational design principle of DataPilot is that **the AI does not calculate the numbers, and the Python engine does not write the story**:
- **Calculated by DataPilot**: All numerical evidence (sample sizes, coefficients, percentages, means, medians, bounds) is computed deterministically in Python using Pandas and NumPy.
- **Explained by AI**: The LLM reasoning layer interprets what the pre-calculated evidence means in domain context.
- **Analytical Cautions**: Contextual warnings accompany every finding (e.g., correlation does not establish causation; subgroup distributions may reflect operational selection biases).
- **Candidate-ID Verification**: Every finding output by the LLM is validated against the deterministic candidate ID map. Any hallucinated IDs are automatically discarded with clean fallback to deterministic rankings.

### 3. Serious, High-Density Analytical UI
- Built with **React 19**, **TypeScript**, **Vite 8**, and **Tailwind CSS**.
- Restrained color system: crisp light-neutral backdrop (`#f9fafb`), clean white cards, dark neutral typography, single subtle indigo accent.
- Micro-visual callouts (correlation gauge, subgroup comparison bar, temporal cycle delta) implemented in pure SVG and Tailwind without heavy chart dependencies.
- Expandable technical evidence drawer with structured key-value tables and raw JSON inspection for technical evaluation.
- Built-in sample dataset generator for 1-click evaluation of real multi-variable discovery.

---

## 🗂 Project Structure

```
datapoilot/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── analysis.py      # Discovery, profiling, tools, and agent endpoints
│   │   │       └── upload.py        # Dataset upload, retrieval, and deletion
│   │   ├── models/
│   │   │   └── schemas.py       # Pydantic models for datasets, profiles, findings
│   │   ├── services/
│   │   │   ├── discovery_engine.py # Statistical discovery algorithms & LLM synthesis
│   │   │   ├── ai_agent.py      # Agent orchestration & multi-turn execution
│   │   │   ├── dataset_store.py # Disk-backed dataset store with in-memory cache
│   │   │   └── providers/       # Gemini and OpenAI-compatible Gemma providers
│   │   ├── tools/               # Modular analytical tools (profiling, correlations, etc.)
│   │   ├── config.py            # Pydantic Settings & environment variables
│   │   └── main.py              # FastAPI app initialization & CORS middleware
│   └── tests/                   # 53 comprehensive pytest unit & integration tests
│
├── frontend/
│   ├── src/
│   │   ├── api/                 # Typed API client, dataset APIs, discovery APIs
│   │   ├── components/
│   │   │   ├── Header.tsx       # App header with live backend status indicator
│   │   │   ├── UploadZone.tsx   # Drag-and-drop CSV uploader & sample loader
│   │   │   ├── DatasetOverview.tsx # Compact metadata overview & schema viewer
│   │   │   ├── DiscoveryCTA.tsx # Primary "Discover Hidden Patterns" action
│   │   │   ├── DiscoveryProgress.tsx # 7-stage staged investigation progress checklist
│   │   │   ├── DiscoveryReportView.tsx # Summary metrics strip & category filter bar
│   │   │   ├── DiscoveryCard.tsx # Finding card with trust boxes & evidence drawer
│   │   │   ├── VisualCallout.tsx # Micro-visuals for correlations, groups, time cycles
│   │   │   ├── EmptyState.tsx   # Clean handling of zero-finding edge cases
│   │   │   └── ErrorState.tsx   # Human-readable error recovery
│   │   ├── mocks/               # Isolated offline mock fixtures
│   │   ├── App.tsx              # Main application discovery state machine
│   │   └── index.css            # Tailwind base styling and typography
│   ├── vite.config.ts           # Vite configuration with backend proxy
│   └── package.json
│
├── .env.example                 # Environment template
└── README.md                    # Project documentation
```

---

## 🔌 API Reference

### Health & Status
- **`GET /health`**
  Returns service operational status, active model provider, and API key configuration flag.

### Datasets
- **`POST /api/v1/datasets/upload`**
  - **Payload**: Multipart form `file: UploadFile` (`.csv`)
  - **Response (201)**: `DatasetSummary` (`dataset_id`, `filename`, `row_count`, `column_count`, `columns`, `memory_mb`, `created_at`)
- **`GET /api/v1/datasets/{dataset_id}`**
  - Returns `DatasetSummary` for the loaded dataset.
- **`POST /api/v1/datasets/{dataset_id}/profile`**
  - Runs full profiling returning `ProfileReport` (column types, null counts, unique counts, sample rows, duplicates).

### Questionless Discovery
- **`POST /api/v1/discovery`**
  - **Request Body**:
    ```json
    {
      "dataset_id": "980e5df5-a3c4-4a0e-8ecd-1b9e0324414d",
      "max_findings": 5
    }
    ```
  - **Response (200)**: `DiscoveryResponse`
    ```json
    {
      "dataset_id": "980e5df5-a3c4-4a0e-8ecd-1b9e0324414d",
      "filename": "quarterly_transactions.csv",
      "summary": {
        "rows": 12480,
        "columns": 14,
        "candidates_examined": 142,
        "findings_returned": 5,
        "execution_time_ms": 1574.0
      },
      "findings": [
        {
          "id": "corr_001",
          "type": "correlation",
          "title": "Strong Relationship: customer_age ↔ purchase_amount",
          "columns": ["customer_age", "purchase_amount"],
          "metric": {
            "correlation": 0.732,
            "direction": "Positive",
            "strength": "Strong",
            "sample_size": 11840,
            "p_value": 0.0001
          },
          "evidence": {
            "column_a": "customer_age",
            "column_b": "purchase_amount",
            "correlation": 0.732,
            "sample_size": 11840,
            "p_value": 0.0001,
            "description": "Across 11,840 paired records, customer_age moves directly with purchase_amount (r = 0.73, p < 0.001)."
          },
          "explanation": "Older customers demonstrate higher purchase amounts across this dataset.",
          "caution": "This correlation reflects statistical association in this sample, but does not establish causation.",
          "importance": "high",
          "discovery_score": 84.5
        }
      ]
    }
    ```

---

## 🚀 Getting Started

### Prerequisites
- **Python**: 3.12+
- **Node.js**: 20+ (Node 24 recommended)
- **Package Managers**: `pip` and `npm`
- **Google Gemini API Key** (optional for deterministic discovery; required for AI reasoning synthesis)

### 1. Environment Configuration
Create a `.env` file in the repository root:
```bash
# Model Provider: "gemini" (default) or "gemma"
AI_PROVIDER=gemini

# Google Gemini Configuration
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite

# Optional: Groq / OpenAI-compatible Gemma Configuration
GEMMA_API_KEY=your_groq_api_key_here
GEMMA_MODEL=gemma2-9b-it
GEMMA_API_BASE=https://api.groq.com/openai/v1
```

### 2. Backend Setup
```bash
cd backend

# Create and activate virtual environment
python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the development server
uvicorn app.main:app --port 8000 --reload
```
The backend API will be available at `http://localhost:8000`. Interactive OpenAPI documentation is accessible at `http://localhost:8000/docs`.

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start Vite development server
npm run dev
```
Open your browser to `http://localhost:5173`. The Vite development server automatically proxies `/api` and `/health` requests to `http://localhost:8000`.

---

## 🧪 Testing & Verification

### Running Backend Tests
The backend test suite includes 53 tests covering API endpoints, dataset ingestion, all 6 discovery algorithms, LLM candidate validation, and error fallback modes:
```bash
# From repository root:
pytest backend/tests -v
```

### Running Frontend Verification
```bash
cd frontend

# Run linter
npm run lint

# Run TypeScript check & production build
npm run build
```

---

## 📄 License
MIT License. Built for hackathon demonstration.
