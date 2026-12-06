# Databricks notebook source
"""
Notebook 2: Azure AI Handler
This notebook contains the Azure AI Foundry integration logic.
Can be called from Notebook 1 using %run or imported as a module.
"""

# COMMAND ----------

# MAGIC %md
# MAGIC # Azure AI Foundry Handler
# MAGIC Core integration logic for Azure AI Foundry operations

# COMMAND ----------

import sys
import logging
from typing import Optional, Dict, Any, List

# Add project root to path
sys.path.insert(0, '/Workspace/path/to/your/repo')

from config.config import AppConfig
from src.azure_ai_client import AzureAIFoundryClient

# COMMAND ----------

# Setup logging
AppConfig.setup_logging()
logger = logging.getLogger(__name__)

# COMMAND ----------

class AzureAIHandler:
    """
    Handler for Azure AI Foundry operations.
    This class wraps the AzureAIFoundryClient for notebook usage.
    """
    
    def __init__(self):
        """Initialize the Azure AI handler"""
        self.config = AppConfig()
        self.client = AzureAIFoundryClient(
            api_key=self.config.azure_ai.api_key,
            api_endpoint=self.config.azure_ai.api_endpoint,
            model_name=self.config.azure_ai.model_name,
            api_version=self.config.azure_ai.api_version,
            timeout=self.config.azure_ai.timeout
        )
        logger.info("AzureAIHandler initialized")
    
    def create_and_interact(
        self,
        user_message: str,
        agent_name: str = "DefaultAgent",
        agent_description: str = "Default agent",
        agent_instructions: str = "You are a helpful assistant."
    ) -> Dict[str, Any]:
        """
        Create an agent, thread, and interact in one step.
        
        Args:
            user_message: User query
            agent_name: Name of the agent
            agent_description: Description of the agent
            agent_instructions: System instructions
            
        Returns:
            Response with all metadata
        """
        logger.info(f"Starting create_and_interact flow with message: {user_message[:100]}...")
        
        try:
            # Create agent
            agent = self.client.create_agent(
                name=agent_name,
                description=agent_description,
                instructions=agent_instructions
            )
            logger.info(f"Agent created: {agent.id}")
            
            # Create thread
            thread = self.client.create_thread()
            logger.info(f"Thread created: {thread.id}")
            
            # Send message
            response = self.client.send_message(
                agent_id=agent.id,
                thread_id=thread.id,
                message=user_message
            )
            logger.info("Message processed successfully")
            
            return {
                "status": "success",
                "agent_id": agent.id,
                "thread_id": thread.id,
                "message": user_message,
                "response": response
            }
        
        except Exception as e:
            logger.error(f"Error in create_and_interact: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "message": user_message
            }
    
    def continue_conversation(
        self,
        agent_id: str,
        thread_id: str,
        user_message: str
    ) -> Dict[str, Any]:
        """
        Continue an existing conversation.
        
        Args:
            agent_id: Agent ID
            thread_id: Thread ID
            user_message: User message
            
        Returns:
            Response with all metadata
        """
        logger.info(f"Continuing conversation in thread {thread_id}")
        
        try:
            response = self.client.send_message(
                agent_id=agent_id,
                thread_id=thread_id,
                message=user_message
            )
            logger.info("Message processed successfully")
            
            return {
                "status": "success",
                "agent_id": agent_id,
                "thread_id": thread_id,
                "message": user_message,
                "response": response
            }
        
        except Exception as e:
            logger.error(f"Error in continue_conversation: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "message": user_message,
                "agent_id": agent_id,
                "thread_id": thread_id
            }
    
    def get_history(self, thread_id: str) -> List[Dict[str, str]]:
        """Get conversation history"""
        return self.client.get_thread_history(thread_id)
    
    def cleanup_thread(self, thread_id: str) -> bool:
        """Cleanup a thread"""
        return self.client.delete_thread(thread_id)

# COMMAND ----------

# Export handler instance for use in other notebooks
azure_handler = AzureAIHandler()

# COMMAND ----------

# Example usage
if __name__ == "__main__":
    logger.info("Running Azure AI Handler examples")
    
    # Example 1: Create and interact
    result = azure_handler.create_and_interact(
        user_message="What is machine learning?",
        agent_name="MLTutor",
        agent_instructions="You are an expert machine learning tutor."
    )
    
    print("\n" + "="*80)
    print("EXAMPLE 1: Create and Interact")
    print("="*80)
    print(result)
    
    # Example 2: Continue conversation
    if result['status'] == 'success':
        follow_up = azure_handler.continue_conversation(
            agent_id=result['agent_id'],
            thread_id=result['thread_id'],
            user_message="Can you explain supervised learning?"
        )
        
        print("\n" + "="*80)
        print("EXAMPLE 2: Continue Conversation")
        print("="*80)
        print(follow_up)
        
        # Example 3: Get history
        history = azure_handler.get_history(result['thread_id'])
        
        print("\n" + "="*80)
        print("EXAMPLE 3: Conversation History")
        print("="*80)
        for msg in history:
            print(f"{msg['role']}: {msg['content'][:100]}...")
        
        # Cleanup
        azure_handler.cleanup_thread(result['thread_id'])