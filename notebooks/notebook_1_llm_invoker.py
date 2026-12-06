# Databricks notebook source
"""
Notebook 1: LLM Invoker
This notebook demonstrates how to use the LLM invoker to call Azure AI agents.
Run this as a Databricks job to trigger AI requests.
"""

# COMMAND ----------

# MAGIC %md
# MAGIC # LLM Invoker - Databricks Job Entry Point
# MAGIC This notebook orchestrates LLM invocations for your Databricks workflows.

# COMMAND ----------

import sys
import json
import logging
from typing import Dict, Any

# Add project root to path
sys.path.insert(0, '/Workspace/path/to/your/repo')

from config.config import AppConfig, DatabricksConfig
from src.llm_invoker import LLMInvoker

# COMMAND ----------

# Setup logging
AppConfig.setup_logging()
logger = logging.getLogger(__name__)

# COMMAND ----------

def llm_invoker(
    prompt: str,
    agent_name: str = "DataAssistant",
    agent_description: str = "A helpful assistant for data analysis",
    agent_instructions: str = "You are a helpful assistant specialized in data analysis and insights.",
    cleanup: bool = True
) -> Dict[str, Any]:
    """
    Main LLM invoker function.
    This is the primary function called by Databricks jobs.
    
    Args:
        prompt: The user prompt/query
        agent_name: Name of the agent to create
        agent_description: Description of the agent
        agent_instructions: System instructions for the agent
        cleanup: Whether to cleanup resources after invocation
        
    Returns:
        Dictionary with response and metadata
    """
    logger.info(f"Starting LLM invocation with prompt: {prompt[:100]}...")
    
    invoker = None
    
    try:
        # Initialize invoker
        invoker = LLMInvoker()
        logger.info("LLMInvoker initialized")
        
        # Setup agent
        agent_id = invoker.setup_agent(
            agent_name=agent_name,
            description=agent_description,
            instructions=agent_instructions
        )
        logger.info(f"Agent setup completed: {agent_id}")
        
        # Start conversation
        thread_id = invoker.start_conversation()
        logger.info(f"Conversation started: {thread_id}")
        
        # Invoke LLM
        result = invoker.invoke(prompt=prompt)
        
        # Get conversation history
        history = invoker.get_conversation_history()
        result['conversation_history'] = history
        
        logger.info(f"LLM invocation result: {result['status']}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error in llm_invoker: {str(e)}")
        return {
            "status": "error",
            "error": str(e),
            "response": None,
            "prompt": prompt
        }
    
    finally:
        # Cleanup resources
        if cleanup and invoker:
            invoker.cleanup()
            logger.info("Resources cleaned up")

# COMMAND ----------

# Example usage - can be parameterized via Databricks jobs
if __name__ == "__main__":
    # Get parameters from Databricks job or widgets
    dbutils_widgets_get = dbutils.widgets.get if 'dbutils' in dir() else lambda x, y="": y
    
    prompt = dbutils_widgets_get("prompt", "What are the key metrics in our dataset?")
    agent_name = dbutils_widgets_get("agent_name", "DataAssistant")
    
    logger.info(f"Executing LLM Invoker with prompt: {prompt}")
    
    result = llm_invoker(
        prompt=prompt,
        agent_name=agent_name
    )
    
    # Display results
    print("\n" + "="*80)
    print("LLM RESPONSE")
    print("="*80)
    print(json.dumps(result, indent=2, default=str))
    print("="*80)

# COMMAND ----------

# Optional: Save results to Delta table
# spark.createDataFrame([result]).write.mode("append").option("mergeSchema", "true").saveAsTable("llm_invocations_log")