from typing import TypedDict, Dict, Any, List
from langgraph.graph import StateGraph, END
from orchestration.state import TelecomAssistantState
from langchain_openai import ChatOpenAI
from config.config import DEFAULT_MODEL

# Import agent processors
from agents.billing_agents import process_billing_query
from agents.network_agents import process_network_query
from agents.service_agents import process_recommendation_query
from agents.knowledge_agents import process_knowledge_query

# Initialize LLM for classification
llm = ChatOpenAI(model=DEFAULT_MODEL, temperature=0)

def classify_query(state: TelecomAssistantState) -> TelecomAssistantState:
    """Classify the query into different categories using LLM"""
    
    query = state["query"].lower()
    
    # Use LLM to classify the query
    classification_prompt = f"""Classify the following customer query into ONE of these categories:
    1. billing_account - Questions about bills, charges, payments, account balance
    2. network_troubleshooting - Issues with connectivity, signal, calls, data, network problems
    3. service_recommendation - Questions about plans, upgrades, best options, plan comparisons
    4. knowledge_retrieval - How-to questions, technical setup, configurations, general information
    
    Customer query: "{state['query']}"
    
    Respond with ONLY the category name (billing_account, network_troubleshooting, service_recommendation, or knowledge_retrieval).
    """
    
    try:
        response = llm.invoke(classification_prompt)
        classification = response.content.strip().lower()
        
        # Validate classification
        valid_classifications = ["billing_account", "network_troubleshooting", "service_recommendation", "knowledge_retrieval"]
        if classification not in valid_classifications:
            # Fallback to keyword-based classification
            classification = fallback_classification(query)
    except:
        # Fallback to keyword-based classification
        classification = fallback_classification(query)
    
    print(f"Query classified as: {classification}")
    return {**state, "classification": classification}

def fallback_classification(query: str) -> str:
    """Fallback keyword-based classification"""
    if any(word in query for word in ["bill", "charge", "payment", "account", "cost", "fee", "invoice"]):
        return "billing_account"
    elif any(word in query for word in ["network", "signal", "connection", "call", "data", "slow", "speed", "connectivity", "dropping"]):
        return "network_troubleshooting"
    elif any(word in query for word in ["plan", "recommend", "best", "upgrade", "family", "package", "option"]):
        return "service_recommendation"
    elif any(word in query for word in ["how", "what", "configure", "setup", "apn", "volte", "enable", "setting"]):
        return "knowledge_retrieval"
    else:
        return "knowledge_retrieval"  # Default

def route_query(state: TelecomAssistantState) -> str:
    """Route the query to the appropriate node based on classification"""
    
    classification = state.get("classification", "")
    
    routing_map = {
        "billing_account": "crew_ai_node",
        "network_troubleshooting": "autogen_node",
        "service_recommendation": "langchain_node",
        "knowledge_retrieval": "llamaindex_node"
    }
    
    return routing_map.get(classification, "fallback_handler")

def crew_ai_node(state: TelecomAssistantState) -> TelecomAssistantState:
    """Handle billing and account queries using CrewAI"""
    
    print("Processing with CrewAI...")
    try:
        customer_email = state.get("customer_info", {}).get("email", "unknown@example.com")
        response = process_billing_query(customer_email, state["query"])
        return {**state, "intermediate_responses": {"crew_ai": response}}
    except Exception as e:
        error_msg = f"Error in CrewAI processing: {str(e)}"
        print(error_msg)
        return {**state, "intermediate_responses": {"crew_ai": error_msg}}

def autogen_node(state: TelecomAssistantState) -> TelecomAssistantState:
    """Handle network troubleshooting using AutoGen"""
    
    print("Processing with AutoGen...")
    try:
        response = process_network_query(state["query"])
        return {**state, "intermediate_responses": {"autogen": response}}
    except Exception as e:
        error_msg = f"Error in AutoGen processing: {str(e)}"
        print(error_msg)
        return {**state, "intermediate_responses": {"autogen": error_msg}}

def langchain_node(state: TelecomAssistantState) -> TelecomAssistantState:
    """Handle service recommendations using LangChain"""
    
    print("Processing with LangChain...")
    try:
        response = process_recommendation_query(state["query"])
        return {**state, "intermediate_responses": {"langchain": response}}
    except Exception as e:
        error_msg = f"Error in LangChain processing: {str(e)}"
        print(error_msg)
        return {**state, "intermediate_responses": {"langchain": error_msg}}

def llamaindex_node(state: TelecomAssistantState) -> TelecomAssistantState:
    """Handle knowledge retrieval using LlamaIndex"""
    
    print("Processing with LlamaIndex...")
    try:
        response = process_knowledge_query(state["query"])
        return {**state, "intermediate_responses": {"llamaindex": response}}
    except Exception as e:
        error_msg = f"Error in LlamaIndex processing: {str(e)}"
        print(error_msg)
        return {**state, "intermediate_responses": {"llamaindex": error_msg}}

def fallback_handler(state: TelecomAssistantState) -> TelecomAssistantState:
    """Handle queries that don't fit other categories"""
    
    response = """I'm not sure how to help with that specific question. Could you try rephrasing or ask about:
    - Our services and plans
    - Billing and account questions
    - Network issues and troubleshooting
    - Technical support and setup
    """
    return {**state, "intermediate_responses": {"fallback": response}}

def formulate_response(state: TelecomAssistantState) -> TelecomAssistantState:
    """Create final response from intermediate results"""
    
    intermediate_responses = state.get("intermediate_responses", {})
    
    if not intermediate_responses:
        response_value = "I apologize, but I couldn't process your request. Please try again."
    else:
        # Extract the response from whichever node was called
        response_value = next(iter(intermediate_responses.values()))
    
    return {**state, "final_response": response_value}

def create_graph():
    """Create and return the workflow graph"""
    
    # Build the graph
    workflow = StateGraph(TelecomAssistantState)
    
    # Add nodes
    workflow.add_node("classify_query", classify_query)
    workflow.add_node("crew_ai_node", crew_ai_node)
    workflow.add_node("autogen_node", autogen_node)
    workflow.add_node("langchain_node", langchain_node)
    workflow.add_node("llamaindex_node", llamaindex_node)
    workflow.add_node("fallback_handler", fallback_handler)
    workflow.add_node("formulate_response", formulate_response)
    
    # Add conditional edges from classification to appropriate node
    workflow.add_conditional_edges(
        "classify_query",
        route_query,
        {
            "crew_ai_node": "crew_ai_node",
            "autogen_node": "autogen_node",
            "langchain_node": "langchain_node",
            "llamaindex_node": "llamaindex_node",
            "fallback_handler": "fallback_handler"
        }
    )
    
    # Add edges from each processing node to response formulation
    workflow.add_edge("crew_ai_node", "formulate_response")
    workflow.add_edge("autogen_node", "formulate_response")
    workflow.add_edge("langchain_node", "formulate_response")
    workflow.add_edge("llamaindex_node", "formulate_response")
    workflow.add_edge("fallback_handler", "formulate_response")
    workflow.add_edge("formulate_response", END)
    
    # Set the entry point
    workflow.set_entry_point("classify_query")
    
    # Compile the graph
    compiled_graph = workflow.compile()
    print("LangGraph workflow created successfully")
    
    return compiled_graph
