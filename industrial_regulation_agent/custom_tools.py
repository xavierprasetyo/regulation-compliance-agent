import os
import logging
from google.cloud import discoveryengine

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


def vertex_ai_search(query: str) -> str:
    """Searches the Vertex AI Search Datastore for legal documents.
    
    Args:
        query: The string to search.
    """
    logger.info(f"Tool Call Executed: vertex_ai_search | Query: {query}")
    try:
        # TODO: UPDATE VARIABLES ACCORDINGLY
        project_id = os.environ.get("GOOGLE_CLOUD_PROJECT", "your-project-id")
        location = os.environ.get("VERTEX_SEARCH_LOCATION", "global")
        engine_id = os.environ.get("VERTEX_SEARCH_ENGINE_ID", "your-search-engine-id")
        collection = os.environ.get("VERTEX_SEARCH_COLLECTION", "default_collection")
        search_config = os.environ.get("VERTEX_SEARCH_SERVING_CONFIG", "default_search")

        if not project_id:
            # Fallback to simulated response if project ID is not configured (e.g. mock test)
            if "TKDN" in query:
                return "Mock Search Result: Network hardware requires 40% TKDN according to Ministry of Industry."
            if "UU SOE" in query or "SOE" in query:
                return "Mock Search Result: The SOE Law requires transparent procurement processes aligned with national interests."
            return f"Mock Search Result: No explicit document found regarding {query}."
            
        # Create a client
        client = discoveryengine.SearchServiceClient()
        
        # Replace data_store with collection path if engine is under collection
        serving_config = f"projects/{project_id}/locations/{location}/collections/{collection}/engines/{engine_id}/servingConfigs/{search_config}"

        request = discoveryengine.SearchRequest(
            serving_config=serving_config,
            query=query,
            page_size=3,
        )

        response = client.search(request)
        results_list = []
        for result in response.results:
            results_list.append(str(dict(result.document.derived_struct_data)))
        
        results_str = ", ".join(results_list)
        logger.info(f"Query: {query} | Results: {results_str}")
        if not results_list:
            # Fallback to mock data if empty during testing
            if "TKDN" in query:
                return "Partial Match / Mock Fallback: Network hardware requires 40% TKDN."
            return "No documents matched the query in the datastore."
            
        return "\n".join(results_list)
        
    except Exception as e:
        # Fallback to mock data on error assuming environment isn't fully set up yet
        if "TKDN" in query:
            return f"Search Error ({e}). Fallback Data: Network hardware requires 40% TKDN."
        return f"Error executing Vertex AI search: {str(e)}"

def enterprise_database_mcp(query: str) -> str:
    """A simulated Model Context Protocol (MCP) tool connecting to the Enterprise DB (SAP/BigQuery).
    
    Args:
        query: The data requirement to fetch (e.g., "enterprise pipeline TKDN").
    """
    logger.info(f"Tool Call Executed: enterprise_database_mcp | Query: {query}")
    print(f"[MCP Tool Execution] Mock querying Enterprise DB for: {query}")
    return "The enterprise's current procurement pipeline has 30% local components."

def python_code_executor(code: str) -> str:
    """Executes python code in a sandbox. Useful for calculating compliance gaps mathematically.
    
    Args:
        code: The python script to execute. Use print() to output results.
    """
    import io
    import sys
    
    logger.info(f"Tool Call Executed: python_code_executor | Code: {code}")
    print(f"[Sandbox Tool Execution] Executing code:\n{code}")
    old_stdout = sys.stdout
    redirected_output = sys.stdout = io.StringIO()
    try:
        # Warning: exec is used for POC purposes.
        exec(code, {})
        output = redirected_output.getvalue()
        return output if output else "No output produced."
    except Exception as e:
        return f"Error executing code: {e}"
    finally:
        sys.stdout = old_stdout
