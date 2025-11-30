from llama_index.core import VectorStoreIndex, SQLDatabase, get_response_synthesizer
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.core.query_engine import RetrieverQueryEngine, NLSQLTableQueryEngine, RouterQueryEngine
from llama_index.core.selectors import LLMSingleSelector
from llama_index.core.tools import QueryEngineTool, ToolMetadata
from llama_index.llms.openai import OpenAI
from utils.document_loader import create_vector_index
from utils.database import get_sqlalchemy_engine
from config.config import DEFAULT_MODEL
import os

# Cache for query engine
_query_engine = None

def create_knowledge_engine():
    """Create and return a LlamaIndex query engine for knowledge retrieval"""
    
    global _query_engine
    
    if _query_engine is not None:
        return _query_engine
    
    try:
        # Initialize LLM
        llm = OpenAI(model=DEFAULT_MODEL, temperature=0)
        
        # Create vector index for documents
        print("Loading vector index...")
        vector_index = create_vector_index()
        
        if vector_index is None:
            print("Warning: Vector index creation failed, using SQL only")
            # Fallback to SQL only
            engine = get_sqlalchemy_engine()
            sql_database = SQLDatabase(engine)
            sql_query_engine = NLSQLTableQueryEngine(
                sql_database=sql_database,
                llm=llm,
                tables=["coverage_quality", "device_compatibility", "common_network_issues", "service_areas"]
            )
            _query_engine = sql_query_engine
            return _query_engine
        
        # Set up vector search query engine
        vector_query_engine = vector_index.as_query_engine(
            similarity_top_k=3,
            llm=llm,
        )
        
        # Connect to the database for factual queries
        engine = get_sqlalchemy_engine()
        sql_database = SQLDatabase(engine)
        
        # Create SQL query engine
        sql_query_engine = NLSQLTableQueryEngine(
            sql_database=sql_database,
            llm=llm,
            tables=["coverage_quality", "device_compatibility", "common_network_issues", "service_areas"]
        )
        
        # Create query engine tools
        vector_tool = QueryEngineTool(
            query_engine=vector_query_engine,
            metadata=ToolMetadata(
                name="vector_search",
                description="""Use this tool for conceptual, procedural, or how-to questions such as:
                - How do I set up VoLTE?
                - What's the process for international roaming?
                - How to configure APN settings?
                - What are the benefits of 5G?
                - Troubleshooting steps for common issues
                
                This tool searches through documentation and guides."""
            ),
        )
        
        sql_tool = QueryEngineTool(
            query_engine=sql_query_engine,
            metadata=ToolMetadata(
                name="sql_database",
                description="""Use this tool for factual, data-driven questions such as:
                - Which areas have 5G coverage?
                - Is device X compatible with VoLTE?
                - What are the known network issues in location Y?
                - Signal strength in specific areas
                - Device compatibility information
                
                This tool queries structured data from the database."""
            ),
        )
        
        # Create router query engine
        query_engine = RouterQueryEngine(
            selector=LLMSingleSelector.from_defaults(llm=llm),
            query_engine_tools=[vector_tool, sql_tool],
            llm=llm,
        )
        
        _query_engine = query_engine
        print("Knowledge engine created successfully")
        return query_engine
        
    except Exception as e:
        print(f"Error creating knowledge engine: {e}")
        # Return a simple fallback
        llm = OpenAI(model=DEFAULT_MODEL, temperature=0)
        engine = get_sqlalchemy_engine()
        sql_database = SQLDatabase(engine)
        sql_query_engine = NLSQLTableQueryEngine(
            sql_database=sql_database,
            llm=llm,
        )
        _query_engine = sql_query_engine
        return _query_engine

def process_knowledge_query(query):
    """Process a knowledge retrieval query using the LlamaIndex query engine"""
    
    try:
        # Create or get the knowledge engine
        engine = create_knowledge_engine()
        
        # Process the query
        response = engine.query(query)
        
        # Format the response
        answer = str(response)
        
        # Add source attribution if available
        if hasattr(response, 'source_nodes') and response.source_nodes:
            sources = set()
            for node in response.source_nodes:
                if hasattr(node, 'metadata') and 'file_name' in node.metadata:
                    sources.add(node.metadata['file_name'])
            
            if sources:
                answer += f"\n\nSources: {', '.join(sources)}"
        
        return answer
        
    except Exception as e:
        return f"Error processing knowledge query: {str(e)}"
