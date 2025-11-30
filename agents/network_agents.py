from langchain_openai import ChatOpenAI
from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import ChatPromptTemplate
from utils.database import get_sqlalchemy_engine
from config.config import DEFAULT_MODEL
import os

def create_network_agents():
    """Create and return a network troubleshooting assistant"""
    
    # Create LLM instance
    llm = ChatOpenAI(
        model=DEFAULT_MODEL,
        temperature=0.2,
    )
    
    return llm

def process_network_query(query):
    """Process a network troubleshooting query using LLM-based analysis"""
    
    try:
        # Create LLM
        llm = create_network_agents()
        
        # Create a comprehensive prompt for network troubleshooting
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a network troubleshooting expert team with three specialties:

1. **Network Diagnostics Expert**: You check for known outages, analyze network performance metrics, and identify if issues are widespread or localized.

2. **Device Configuration Expert**: You provide device-specific troubleshooting steps for iOS, Android, and other devices.

3. **Solution Integrator**: You combine all insights into a clear, prioritized action plan.

When analyzing network issues:
- First check if it's a known network outage or maintenance issue
- Then consider device-specific problems (settings, software, hardware)
- Finally, provide a step-by-step troubleshooting plan

Format your response as:
1. **Issue Analysis**: What's likely causing the problem
2. **Immediate Checks**: Quick things to verify first
3. **Step-by-Step Solution**: Numbered steps from simplest to most complex
4. **If Problem Persists**: What to do if none of the steps work"""),
            ("human", "{query}")
        ])
        
        # Format and invoke
        messages = prompt.format_messages(query=query)
        response = llm.invoke(messages)
        
        return response.content
        
    except Exception as e:
        return f"Error processing network query: {str(e)}\n\nPlease try rephrasing your question or contact support for immediate assistance."
