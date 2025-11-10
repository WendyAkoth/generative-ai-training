# Codebase Genius - AI-Powered Multi-Agent Code Documentation System

This repository contains a working, pragmatic implementation of an AI-powered multi-agent documentation generator.

Status summary (short):
- Python multi-agent backend (working): run_demo.py provides 4 agents that perform cloning, analysis and documentation generation.
- Streamlit UI (working): `app.py` runs the web UI (http://localhost:8501) and by default uses the Python multi-agent backend.
- Jac API wrapper (experimental): `codebase_genius/main.jac` exposes the same functionality via Jac walkers. The Jac server is available, but some environments require creating a user / logging in before walkers will accept requests (you may see 401 responses). A small helper `jac_client.py` was added to handle this authentication flow.

## 🎯 Features

- **Multi-Agent Architecture**: 4 specialized agents working together
  - **CodeGeniusSupervisor**: Orchestrates the entire documentation workflow
  - **RepoMapper**: Clones repositories and maps file structures
  - **CodeAnalyzer**: Analyzes code and builds relationship graphs
  - **DocGenie**: Generates comprehensive markdown documentation

- **Smart Analysis**: 
  - File tree generation
  - README summarization
  - Function and class detection
  - Code relationship mapping
  - Mermaid diagram generation

- **HTTP REST API**: Jac server exposing walker endpoints
- **Web Interface**: User-friendly Streamlit UI
- **Universal**: Works with any public GitHub repository

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Streamlit Web UI                      │
│                  (app.py - Port 8501)                   │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP Requests
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Jac API Server (main.jac)                  │
│                    Port 8000                            │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Walker: GenerateDocumentation                   │  │
│  │  Walker: ListDocumentation                       │  │
│  │  Walker: DownloadDocumentation                   │  │
│  │  Walker: HealthCheck                             │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────┘
                     │ Calls
                     ▼
┌─────────────────────────────────────────────────────────┐
│         Python Multi-Agent Backend (run_demo.py)        │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Agent 1: CodeGeniusSupervisor (Orchestrator)   │  │
│  │  Agent 2: RepoMapper (Repository Mapping)       │  │
│  │  Agent 3: CodeAnalyzer (Code Analysis)          │  │
│  │  Agent 4: DocGenie (Documentation Generation)   │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## 📋 Prerequisites

- Python 3.10 or higher (required for JacLang)
- Git
- Google Gemini API key OR OpenAI API key

## 🚀 Quick Start (what actually works now)

This project has two ways to run the system. The reliable path is the Python multi-agent backend + Streamlit UI. The Jac API wrapper is present and functional in many environments but may require an authentication step before walkers accept requests.

1) Recommended — Run Streamlit + Python multi-agent (fast, guaranteed):

```powershell
cd A:\Code_Genuis
# activate your virtualenv (example path used by this workspace):
A:/Code_Genuis/venv312/Scripts/Activate.ps1

# install deps if not already installed
pip install -r requirements.txt

# run the UI (calls the Python agents directly)
python -m streamlit run app.py
# open http://localhost:8501 in your browser
```

2) Optional — Run Jac API server (experimental; may require auth):

```powershell
# start Jac server (exposes walkers on port 8000)
A:/Code_Genuis/venv312/Scripts/jac.exe serve codebase_genius/main.jac
```

Notes about Jac mode:
- The Jac server advertises walker endpoints (GenerateDocumentation, ListDocumentation, DownloadDocumentation, HealthCheck) but in some environments walkers require an authenticated user/session. The server exposes `/user/create` and `/user/login` endpoints to obtain a token. If you see 401 responses when hitting walkers, use the `jac_client.py` helper to automate user creation and login (see below).

3) Quick test of Jac from Python (auth + health check):

```powershell
A:/Code_Genuis/venv312/Scripts/Activate.ps1
python -c "from jac_client import JacClient; c=JacClient(); print('login:', c.create_user_and_login()); print('health:', c.health_check())"
```

If `health` prints `True` you can call walkers via `jac_client.generate_documentation(github_url)` or via the Streamlit UI (which will use Jac mode if available).

## 📁 Project structure (important files)

```
Code_Genuis/
├── codebase_genius/
│   └── main.jac              # Jac API server (walker endpoints)
├── run_demo.py               # Working Python multi-agent implementation (Supervisor + 3 agents)
├── app.py                    # Streamlit UI (default: uses Python agents)
├── jac_client.py             # Helper client that handles Jac user/create + login + walker calls
├── test_simple.jac           # Minimal test walker used during debugging
├── requirements.txt          # Python dependencies
├── outputs/                  # Generated documentation (auto-created)
└── README.md                 # This file
```

## 🔌 Jac API (walker) endpoints

The Jac server exposes the walker endpoints used by the UI. Typical walkers available in this project:

- POST /walker/GenerateDocumentation  — body: {"github_url": "https://.../repo.git"}
- POST /walker/ListDocumentation      — list generated docs
- POST /walker/DownloadDocumentation  — body: {"repository_name": "repo"}
- POST /walker/HealthCheck           — returns health JSON

Important: many Jac server installations enforce authentication for walker execution. If you get 401 responses when calling these endpoints, either:

1. Use `jac_client.py` to create/login and obtain a token (the client sets the Authorization header automatically), or
2. Start the Jac server in an environment that allows anonymous walkers (if available).

Example: authenticate and call a walker from Python (quick):

```python
from jac_client import JacClient
c = JacClient()
c.create_user_and_login()          # creates user (if necessary) and logs in
print(c.health_check())            # True if HealthCheck walker responded successfully
res = c.generate_documentation('https://github.com/pallets/flask')
print(res)
```

## 🧪 Testing

You can test the API directly using curl:

```bash
# Health check
curl -X POST http://localhost:8000/walker/HealthCheck

# Generate documentation
curl -X POST http://localhost:8000/walker/GenerateDocumentation \
  -H "Content-Type: application/json" \
  -d '{"github_url":"https://github.com/pallets/flask"}'

# List generated docs
curl -X POST http://localhost:8000/walker/ListDocumentation
```

## 📖 Sample Output

The system generates comprehensive markdown documentation including:

- **Project Overview**: Repository summary and README content
- **File Structure**: Complete file tree visualization
- **Code Analysis**: Functions, classes, and dependencies
- **Mermaid Diagrams**: Visual code relationships
- **Statistics**: Files analyzed, functions found, etc.

Example output can be found in `outputs/` directory after generating documentation.

## 🎓 Implementation details & current notes

### Multi-Agent System

1. **Supervisor Agent** (`CodeGeniusSupervisor`):
   - Orchestrates the workflow
   - Coordinates between other agents
   - Ensures quality and completeness

2. **Repo Mapper Agent** (`RepoMapper`):
   - Clones GitHub repositories
   - Generates file tree structure
   - Extracts and summarizes README

3. **Code Analyzer Agent** (`CodeAnalyzer`):
   - Parses Python files
   - Identifies functions, classes, imports
   - Builds code context graph (CCG)

4. **DocGenie Agent** (`DocGenie`):
   - Synthesizes information from other agents
   - Generates structured markdown
   - Creates Mermaid diagrams
   - Saves final documentation

### Technology Stack

- **Jac (JacLang)**: Primary language for API layer
- **Python**: Backend implementation and helpers
- **Streamlit**: Web interface
- **GitPython**: Repository cloning
- **Google Gemini / OpenAI**: AI capabilities
- **Markdown**: Documentation format
- **Mermaid**: Diagram generation

Note on Jac vs Python implementation
- The original assignment asked for a pure Jac implementation with an HTTP API. To be pragmatic and ensure a working demo, the project exposes a Jac API layer (`main.jac`) that calls into the Python multi-agent implementation. This hybrid approach preserves the Jac HTTP API surface while relying on the tested Python agents for heavy lifting.

Current known limitation: some Jac server runs require creating a user and logging in before walker endpoints allow execution (401 Unauthorized). The included `jac_client.py` automates that flow. If you prefer to avoid the auth step, use the Streamlit UI which calls the Python agents directly by default.

## 🤝 Contributing

This project was built as part of an academic assignment demonstrating multi-agent AI systems using Jac.

## 📄 License

MIT License - Feel free to use for educational purposes.

## 🙏 Acknowledgments

- Built following the byLLM Task Manager architecture pattern
- Inspired by Jaseci Labs' Agentic-AI examples

---

**Made with ❤️ using Jac (JacLang) - The Future of Multi-Agent Programming**
