from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_openai import ChatOpenAI
from utils.database import get_sqlalchemy_engine
from config.config import DEFAULT_MODEL

def create_service_agent():
    """Create and return a LangChain agent for service recommendations"""
    
    # Create LLM instance
    llm = ChatOpenAI(model=DEFAULT_MODEL, temperature=0.2)
    
    # Create database connection
    engine = get_sqlalchemy_engine()
    db = SQLDatabase(engine)
    
    # Create SQL agent using the helper function
    agent_executor = create_sql_agent(
        llm=llm,
        db=db,
        agent_type="openai-tools",
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=10,
        prefix="""You are a telecom service advisor who helps customers find the best plan for their needs.

When recommending plans, consider:
1. The customer's usage patterns (data, voice, SMS)
2. Number of people/devices that will use the plan
3. Special requirements (international calling, streaming, etc.)
4. Budget constraints

Always explain WHY a particular plan is a good fit for their needs.

Use the SQL database to query plan information from the service_plans table."""
    )
    
    return agent_executor

def process_recommendation_query(query):
    """Process a service recommendation query using the LangChain agent"""
    
    try:
        # Create the service agent
        agent = create_service_agent()
        
        # Enhance the query with context
        enhanced_query = f"""Based on this customer request: "{query}"
        
        Please:
        1. Query the service_plans table to find available plans
        2. Analyze the features of each plan
        3. Match the customer's stated needs with plan features
        4. Consider the cost-benefit ratio
        5. Recommend the best plan(s) and explain why
        
        Provide a clear recommendation with:
        - Plan name and monthly cost
        - Key features that match their needs
        - Any special benefits or limitations
        - Comparison with alternatives if relevant"""
        
        # Process the query
        response = agent.invoke({"input": enhanced_query})
        
        # Extract and format the response
        if isinstance(response, dict):
            answer = response.get("output", str(response))
        else:
            answer = str(response)
        
        return answer
        
    except Exception as e:
        return f"Error processing recommendation query: {str(e)}"
