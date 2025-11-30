# Quick Start Guide - Telecom Assistant

## Prerequisites
- Python 3.9 or higher
- OpenAI API key
- Windows PowerShell

## Installation Steps

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Set Up Environment Variables
Create a `.env` file in the project root:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 3. Verify Setup
Run the setup script to verify everything is configured:
```powershell
python setup.py
```

This will check:
- ✅ All required packages are installed
- ✅ Environment variables are set
- ✅ Database connection works
- ✅ Documents are available
- ✅ Vector store is initialized

### 4. Run the Application
```powershell
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## First Time Use

### Login as Customer
1. Enter any email (e.g., `customer@example.com`)
2. Select "Customer" as user type
3. Click "Login"

### Try Sample Queries

**Billing Questions:**
```
Why did my bill increase this month?
Can you explain my latest charges?
```

**Network Issues:**
```
I can't make calls from my home
My internet speed is very slow
```

**Plan Recommendations:**
```
What's the best plan for a family of four?
I need unlimited data for streaming
```

**Technical Support:**
```
How do I enable VoLTE on my Android?
What are the APN settings?
```

## Architecture Overview

```
User Query → LangGraph Orchestrator → Route to Appropriate Agent
                                    ↓
              ┌─────────────────────┴─────────────────────┐
              ↓                     ↓                      ↓
        CrewAI (Billing)    AutoGen (Network)    LangChain (Plans)
              ↓                     ↓                      ↓
        LlamaIndex (Knowledge with FAISS Vector DB)
              ↓
         Final Response
```

## Features

### 🤖 Multi-Framework Integration
- **LangGraph**: Orchestrates query routing
- **CrewAI**: Collaborative billing analysis
- **AutoGen**: Multi-agent network troubleshooting  
- **LangChain**: ReAct agent for recommendations
- **LlamaIndex**: RAG with FAISS vector store

### 💾 Database
- SQLite with 13 tables
- Customer data, plans, usage, incidents
- Network coverage and device compatibility

### 📚 Knowledge Base
- Markdown documents in `data/documents/`
- FAISS vector database for semantic search
- Automatic indexing on startup

## Troubleshooting

### "Import could not be resolved" errors
These are just IDE warnings. The code will work if packages are installed:
```powershell
pip install -r requirements.txt --upgrade
```

### Database not found
The database should be at `data/telecom.db`. Verify with:
```powershell
python check_db.py
```

### Vector store errors
Delete and recreate:
```powershell
Remove-Item -Recurse -Force data\vector_store
python setup.py
```

### OpenAI API errors
- Check your API key in `.env`
- Verify you have credits in your OpenAI account
- Check rate limits

## Development Notes

### Adding New Documents
1. Add markdown files to `data/documents/`
2. Delete `data/vector_store/`
3. Run `python setup.py` to reindex

### Modifying Agents
- Billing: `agents/billing_agents.py`
- Network: `agents/network_agents.py`
- Service: `agents/service_agents.py`
- Knowledge: `agents/knowledge_agents.py`

### Changing Routing Logic
Edit `orchestration/graph.py` to modify the LangGraph workflow

## Project Structure
```
telecom_assistant/
├── app.py                    # Main entry point
├── setup.py                  # Setup verification script
├── check_db.py              # Database test script
├── requirements.txt         # Dependencies
├── .env                     # Environment vars (create this)
├── README.md               # Full documentation
├── QUICKSTART.md           # This file
├── data/
│   ├── telecom.db          # SQLite database
│   ├── documents/          # Knowledge base
│   └── vector_store/       # FAISS index (auto-created)
├── config/
│   └── config.py           # Configuration
├── agents/
│   ├── billing_agents.py   # CrewAI
│   ├── network_agents.py   # AutoGen
│   ├── service_agents.py   # LangChain
│   └── knowledge_agents.py # LlamaIndex
├── orchestration/
│   ├── graph.py            # LangGraph
│   └── state.py            # State definition
├── ui/
│   └── streamlit_app.py    # Streamlit UI
└── utils/
    ├── database.py         # DB utilities
    └── document_loader.py  # Vector store
```

## Support

For issues:
1. Check the troubleshooting section
2. Run `python setup.py` to verify configuration
3. Check the console output for detailed error messages

## Next Steps

- Explore different query types
- Try the Admin dashboard
- Customize agents for your use case
- Add more documents to the knowledge base
- Extend the database schema
