"""
Main entry point for Telecom Service Assistant.

For simplicity, this just redirects to the actual UI.
Run with: streamlit run ui/streamlit_app.py
Or use this file: streamlit run app.py
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import streamlit to check API key
import streamlit as st

# Check for OpenAI API key
if not os.getenv("OPENAI_API_KEY"):
    st.error("⚠️ OPENAI_API_KEY not found in environment variables.")
    st.info("Create a .env file in the project root with: OPENAI_API_KEY=your_api_key_here")
    st.stop()

# Import all the code from streamlit_app.py
# We do this by reading and executing it to avoid import issues
streamlit_app_path = project_root / "ui" / "streamlit_app.py"

with open(streamlit_app_path, 'r', encoding='utf-8') as f:
    code = f.read()
    # Remove the duplicate sys.path.append to avoid issues
    code = code.replace('sys.path.append(str(Path(__file__).parent.parent))', '# path already added')
    exec(code)
