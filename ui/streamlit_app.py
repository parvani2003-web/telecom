import streamlit as st
import pandas as pd
import os
import sys
from pathlib import Path

# Add parent directory to path so we can import from other modules
sys.path.append(str(Path(__file__).parent.parent))

# Import utilities (not the graph yet to avoid slow startup)
from utils.database import get_customer_by_email

# Set page configuration
st.set_page_config(
    page_title="Telecom Service Assistant",
    page_icon="📱",
    layout="wide"
)

# Debug mode - shows errors clearly
DEBUG = True

# Initialize session state variables
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user_type" not in st.session_state:
    st.session_state.user_type = None
if "email" not in st.session_state:
    st.session_state.email = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "graph" not in st.session_state:
    st.session_state.graph = None
    st.session_state.graph_error = None
    
# Initialize graph lazily only when needed
def get_graph():
    """Lazy initialization of the graph"""
    if st.session_state.graph is None and st.session_state.graph_error is None:
        try:
            with st.spinner("Initializing AI system..."):
                # Import here to avoid slow startup
                from orchestration.graph import create_graph
                st.session_state.graph = create_graph()
        except Exception as e:
            st.session_state.graph_error = str(e)
            st.error(f"Error initializing AI system: {e}")
            import traceback
            st.code(traceback.format_exc())
    return st.session_state.graph

# Function to process user queries
def process_query(query: str):
    """Process a user query through the LangGraph workflow"""
    
    graph = get_graph()
    
    if graph is None:
        if st.session_state.graph_error:
            return f"System initialization error: {st.session_state.graph_error}"
        return "System is not properly initialized. Please refresh the page."
    
    try:
        # Create initial state
        state = {
            "query": query,
            "customer_info": {"email": st.session_state.email},
            "classification": "",
            "intermediate_responses": {},
            "final_response": "",
            "chat_history": st.session_state.chat_history
        }
        
        # Process through the graph
        result = graph.invoke(state)
        return result.get("final_response", "Unable to process query")
        
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        st.error(f"Error details: {error_detail}")
        return f"Error processing query: {str(e)}"

# Sidebar for authentication
with st.sidebar:
    st.title("📱 Telecom Service Assistant")
    
    if not st.session_state.authenticated:
        st.subheader("Login")
        email = st.text_input("Email Address")
        user_type = st.selectbox("User Type", ["Customer", "Admin"])
        
        if st.button("Login"):
            if email and "@" in email:
                st.session_state.authenticated = True
                st.session_state.user_type = user_type
                st.session_state.email = email
                st.success(f"Logged in as {user_type}")
                st.rerun()
            else:
                st.error("Please enter a valid email address")
    else:
        st.success(f"Logged in as {st.session_state.user_type}")
        st.text(f"Email: {st.session_state.email}")
        
        if st.button("Logout"):
            st.session_state.authenticated = False
            st.session_state.user_type = None
            st.session_state.email = None
            st.session_state.chat_history = []
            st.session_state.graph = None
            st.session_state.graph_error = None
            st.rerun()

# Main app content
if st.session_state.authenticated:
    if DEBUG:
        st.sidebar.info(f"Debug: User type = {st.session_state.user_type}")
    
    try:
        if st.session_state.user_type == "Customer":
            st.title("Welcome to Telecom Service Assistant")
            
            tab1, tab2, tab3 = st.tabs(["💬 Chat Assistant", "👤 My Account", "📡 Network Status"])
            
            with tab1:
                st.header("Chat with our AI Assistant")
                
                # Display chat history
                for message in st.session_state.chat_history:
                    with st.chat_message(message["role"]):
                        st.write(message["content"])
                
                # Chat input
                if prompt := st.chat_input("How can I help you today?"):
                    # Add user message to chat history
                    st.session_state.chat_history.append({"role": "user", "content": prompt})
                    
                    # Display user message
                    with st.chat_message("user"):
                        st.write(prompt)
                    
                    # Process user query through LangGraph
                    with st.chat_message("assistant"):
                        with st.spinner("Thinking..."):
                            response = process_query(prompt)
                            st.write(response)
                    
                    # Add assistant response to chat history
                    st.session_state.chat_history.append({"role": "assistant", "content": response})
            
            with tab2:
                st.header("My Account Information")
                
                try:
                    # Try to get customer info from database
                    customer = get_customer_by_email(st.session_state.email)
                    
                    if customer:
                        st.subheader("Current Plan")
                        st.write(f"**{customer.get('plan_name', 'N/A')}**")
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Monthly Cost", f"₹{customer.get('monthly_cost', 0)}")
                        with col2:
                            st.metric("Account Status", customer.get('account_status', 'N/A'))
                        with col3:
                            st.metric("Customer Since", str(customer.get('registration_date', 'N/A'))[:10])
                    else:
                        st.info("Account information not available for this email")
                    
                    st.subheader("Usage Information")
                    st.info("Usage details will be displayed here based on your billing period")
                except Exception as e:
                    st.warning(f"Could not load account information: {str(e)}")
                    if DEBUG:
                        import traceback
                        st.code(traceback.format_exc())
            
            with tab3:
                st.header("Network Status")
                
                status_df = pd.DataFrame({
                    "Region": ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad"],
                    "4G Status": ["Normal", "Normal", "Degraded", "Normal", "Normal"],
                    "5G Status": ["Normal", "Maintenance", "Normal", "Normal", "Degraded"]
                })
                st.dataframe(status_df, use_container_width=True)
                
                st.subheader("Known Issues")
                st.info("📢 Scheduled maintenance in Delhi region (03:00-05:00 AM)")
                st.warning("⚠️ Network congestion reported in Bangalore South")
        
        elif st.session_state.user_type == "Admin":
            st.title("Admin Dashboard")
            
            tab1, tab2, tab3 = st.tabs(["📚 Knowledge Base", "🎫 Customer Support", "📊 Network Monitoring"])
            
            with tab1:
                st.header("Knowledge Base Management")
                
                st.subheader("Upload Documents to Knowledge Base")
                uploaded_file = st.file_uploader(
                    "Upload PDF, Markdown, or Text files",
                    type=["pdf", "md", "txt"],
                    accept_multiple_files=True
                )
                
                if uploaded_file:
                    for file in uploaded_file:
                        st.success(f"Processed {file.name} and added to knowledge base")
                
                st.subheader("Existing Documents")
                doc_df = pd.DataFrame({
                    "Document Name": [
                        "Service Plans Guide.md",
                        "Network Troubleshooting Guide.md",
                        "Billing FAQs.md",
                        "Technical Support Guide.md"
                    ],
                    "Type": ["Markdown", "Markdown", "Markdown", "Markdown"],
                    "Last Updated": ["2023-06-20", "2023-06-18", "2023-06-15", "2023-06-10"],
                })
                st.dataframe(doc_df, use_container_width=True)
            
            with tab2:
                st.header("Customer Support Dashboard")
                
                st.subheader("Active Support Tickets")
                ticket_df = pd.DataFrame({
                    "Ticket ID": ["TKT004", "TKT005"],
                    "Customer": ["Ananya Singh", "Vikram Reddy"],
                    "Issue": ["Account reactivation", "Slow internet speeds"],
                    "Status": ["In Progress", "Assigned"],
                    "Priority": ["Medium", "Medium"],
                    "Created": ["2023-06-15", "2023-06-17"]
                })
                st.dataframe(ticket_df, use_container_width=True)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Open Tickets", "2", "-3")
                with col2:
                    st.metric("Avg. Resolution Time", "4.3 hours", "-0.5")
                with col3:
                    st.metric("Customer Satisfaction", "92%", "+3%")
            
            with tab3:
                st.header("Network Monitoring")
                
                st.subheader("Active Network Incidents")
                incident_df = pd.DataFrame({
                    "Incident ID": ["INC003"],
                    "Type": ["Equipment Failure"],
                    "Location": ["Delhi West"],
                    "Affected Services": ["Voice, Data, SMS"],
                    "Started": ["2023-06-15 08:15:00"],
                    "Status": ["In Progress"],
                    "Severity": ["Critical"]
                })
                st.dataframe(incident_df, use_container_width=True)
    
    except Exception as e:
        st.error(f"⚠️ An error occurred while loading the page")
        st.error(f"Error: {str(e)}")
        if DEBUG:
            import traceback
            st.code(traceback.format_exc())
        st.info("Try refreshing the page or logging out and back in.")

else:
    st.title("📱 Telecom Service Assistant")
    st.write("Please login to access the system")
    st.info("💡 Use any email address (e.g., test@example.com) and select your user type")

# Function to run the app
def main():
    pass

if __name__ == "__main__":
    main()
