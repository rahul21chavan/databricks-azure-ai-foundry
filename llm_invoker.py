import logging
from typing import Optional, Dict, Any
from src.azure_ai_client import AzureAIFoundryClient
from config.config import AppConfig

logger = logging.getLogger(__name__)


class LLMInvoker:
    """
    Main interface for invoking LLM operations.
    This class orchestrates interactions between Databricks and Azure AI Foundry.
    """
    
    def __init__(self, config: Optional[AppConfig] = None):
        """
        Initialize LLM Invoker.
        
        Args:
            config: AppConfig instance. If None, loads from environment.
        """
        self.config = config or AppConfig()
        self.azure_client = AzureAIFoundryClient(
            api_key=self.config.azure_ai.api_key,
            api_endpoint=self.config.azure_ai.api_endpoint,
            model_name=self.config.azure_ai.model_name,
            api_version=self.config.azure_ai.api_version,
            timeout=self.config.azure_ai.timeout
        )
        self.agent = None
        self.thread = None
        logger.info("LLMInvoker initialized successfully")
    
    def setup_agent(
        self,
        agent_name: str,
        description: Optional[str] = None,
        instructions: Optional[str] = None
    ) -> str:
        """
        Setup an AI agent for interaction.
        
        Args:
            agent_name: Name for the agent
            description: Agent description
            instructions: System instructions
            
        Returns:
            Agent ID
        """
        logger.info(f"Setting up agent: {agent_name}")
        
        try:
            self.agent = self.azure_client.create_agent(
                name=agent_name,
                description=description,
                instructions=instructions
            )
            logger.info(f"Agent setup completed: {self.agent.id}")
            return self.agent.id
        except Exception as e:
            logger.error(f"Failed to setup agent: {str(e)}")
            raise
    
    def start_conversation(self) -> str:
        """
        Start a new conversation thread.
        
        Returns:
            Thread ID
        """
        logger.info("Starting new conversation thread")
        
        try:
            self.thread = self.azure_client.create_thread()
            logger.info(f"Conversation started: {self.thread.id}")
            return self.thread.id
        except Exception as e:
            logger.error(f"Failed to start conversation: {str(e)}")
            raise
    
    def invoke(
        self,
        prompt: str,
        agent_id: Optional[str] = None,
        thread_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Invoke LLM with a prompt.
        
        Args:
            prompt: User prompt/query
            agent_id: Agent ID (optional, uses setup agent if not provided)
            thread_id: Thread ID (optional, uses current thread if not provided)
            
        Returns:
            Response dictionary with status, response, and metadata
        """
        logger.info("Invoking LLM")
        
        if not agent_id and not self.agent:
            error_msg = "No agent available. Please setup_agent() first."
            logger.error(error_msg)
            return {
                "status": "error",
                "error": error_msg,
                "response": None
            }
        
        if not thread_id and not self.thread:
            error_msg = "No thread available. Please start_conversation() first."
            logger.error(error_msg)
            return {
                "status": "error",
                "error": error_msg,
                "response": None
            }
        
        try:
            agent_id = agent_id or self.agent.id
            thread_id = thread_id or self.thread.id
            
            logger.debug(f"Invoking with agent_id={agent_id}, thread_id={thread_id}")
            
            response = self.azure_client.send_message(
                agent_id=agent_id,
                thread_id=thread_id,
                message=prompt
            )
            
            logger.info("LLM invocation successful")
            return {
                "status": "success",
                "response": response,
                "agent_id": agent_id,
                "thread_id": thread_id,
                "prompt": prompt
            }
        except Exception as e:
            logger.error(f"LLM invocation failed: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "response": None,
                "prompt": prompt
            }
    
    def get_conversation_history(self, thread_id: Optional[str] = None) -> list:
        """
        Get conversation history.
        
        Args:
            thread_id: Thread ID (optional, uses current thread if not provided)
            
        Returns:
            List of messages in conversation
        """
        logger.info("Fetching conversation history")
        
        if not thread_id and not self.thread:
            logger.warning("No thread available")
            return []
        
        try:
            thread_id = thread_id or self.thread.id
            history = self.azure_client.get_thread_history(thread_id)
            logger.info(f"Retrieved {len(history)} messages from history")
            return history
        except Exception as e:
            logger.error(f"Failed to get conversation history: {str(e)}")
            return []
    
    def cleanup(self, thread_id: Optional[str] = None) -> bool:
        """
        Cleanup resources (delete thread).
        
        Args:
            thread_id: Thread ID (optional, uses current thread if not provided)
            
        Returns:
            Success status
        """
        logger.info("Cleaning up resources")
        
        if not thread_id and not self.thread:
            logger.warning("No thread to cleanup")
            return True
        
        try:
            thread_id = thread_id or self.thread.id
            success = self.azure_client.delete_thread(thread_id)
            self.thread = None
            logger.info("Cleanup completed successfully")
            return success
        except Exception as e:
            logger.error(f"Cleanup failed: {str(e)}")
            return False