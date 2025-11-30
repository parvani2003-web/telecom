from crewai import Agent, Task, Crew, Process
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_openai import ChatOpenAI
from utils.database import get_sqlalchemy_engine
from config.config import DEFAULT_MODEL, DEFAULT_TEMPERATURE

def create_billing_crew():
    """Create and return a CrewAI crew for handling billing inquiries"""
    
    # Create LLM instance
    llm = ChatOpenAI(model=DEFAULT_MODEL, temperature=DEFAULT_TEMPERATURE)
    
    # Create database connection
    engine = get_sqlalchemy_engine()
    db = SQLDatabase(engine)
    
    # Create SQL toolkit
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    sql_tools = toolkit.get_tools()
    
    # Create Billing Specialist agent
    billing_specialist = Agent(
        role="Billing Specialist",
        goal="Analyze customer bills and explain charges accurately",
        backstory="""You are a senior billing analyst with 10 years of experience in telecom.
        You excel at interpreting billing details, identifying unusual changes, and explaining
        charges in simple terms that customers can understand.""",
        tools=sql_tools,
        llm=llm,
        verbose=True,
        allow_delegation=False
    )
    
    # Create Service Advisor agent
    service_advisor = Agent(
        role="Service Advisor",
        goal="Help customers optimize their telecom service plans",
        backstory="""You are an expert telecom service advisor who helps customers find
        the best plans for their needs. You analyze usage patterns and recommend optimal
        service configurations.""",
        tools=sql_tools,
        llm=llm,
        verbose=True,
        allow_delegation=False
    )
    
    return billing_specialist, service_advisor, llm

def process_billing_query(customer_email, query):
    """Process a billing query using the CrewAI crew"""
    
    try:
        # Create the billing crew
        billing_specialist, service_advisor, llm = create_billing_crew()
        
        # Create tasks for the agents
        analyze_bill_task = Task(
            description=f"""Analyze the billing information for customer with email {customer_email}.
            Customer query: {query}
            
            Tasks:
            1. Retrieve the customer's current and previous bills from customer_usage table
            2. Compare bills to identify any changes in charges
            3. Explain each charge component clearly
            4. Identify any unusual or one-time charges
            5. Verify charges match the customer's service plan
            
            Use SQL queries to get accurate data from the database.""",
            agent=billing_specialist,
            expected_output="Detailed analysis of billing components and any changes"
        )
        
        review_usage_task = Task(
            description=f"""Review usage patterns and plan fit for customer with email {customer_email}.
            Customer query: {query}
            
            Tasks:
            1. Analyze the customer's usage data (data, voice, SMS)
            2. Compare usage with their current plan limits
            3. Identify if they're paying for unused services
            4. Suggest better plans if available
            5. Calculate potential savings or benefits
            
            Use SQL queries to retrieve usage and plan details.""",
            agent=service_advisor,
            expected_output="Usage analysis and plan recommendations"
        )
        
        generate_response_task = Task(
            description=f"""Generate a comprehensive response to the customer's billing query.
            
            Combine insights from:
            - Bill analysis (charges, changes, unusual items)
            - Usage review (patterns, plan fit, recommendations)
            
            Create a clear, friendly response that:
            1. Directly addresses the customer's question
            2. Explains charges in simple terms
            3. Provides specific numbers and dates
            4. Offers helpful recommendations if applicable
            
            Format the response in a structured way with clear sections.""",
            agent=billing_specialist,
            expected_output="Complete customer-friendly response to billing query",
            context=[analyze_bill_task, review_usage_task]
        )
        
        # Create and run the crew
        crew = Crew(
            agents=[billing_specialist, service_advisor],
            tasks=[analyze_bill_task, review_usage_task, generate_response_task],
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        
        return str(result)
        
    except Exception as e:
        return f"Error processing billing query: {str(e)}"
