import logging
import json
from typing import Optional, Dict, Any, List
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import Agent, AgentThread, ThreadMessage
from azure.identity import DefaultAzureCredential
import time
from functools import wraps

logger = logging.getLogger(__name__)


def retry_on_error(max_retries: int = 3, delay: float = 1.0):
    """Decorator to retry failed operations"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        wait_time = delay * (2 ** attempt)
                        logger.warning(
                            f"Attempt {attempt + 1} failed for {func.__name__}. "
                            f"Retrying in {wait_time}s... Error: {str(e)}"
                        )
                        time.sleep(wait_time)
                    else:
                        logger.error(
                            f"All {max_retries} attempts failed for {func.__name__}. "
                            f"Final error: {str(e)}"
                        )
            raise last_exception
        return wrapper
    return decorator


class AzureAIFoundryClient:
    """
    Client for interacting with Azure AI Foundry agents and threads.
    Handles agent creation, thread management, and message passing.
    """
    
    def __init__(
        self,
        api_key: str,
        api_endpoint: str,
        model_name: str,
        api_version: str = "2024-05-01-preview",
        timeout: int = 300
    ):
        """
        Initialize Azure AI Foundry client.
        
        Args:
            api_key: Azure AI API key
            api_endpoint: Azure AI endpoint URL
            model_name: Name of the model to use
            api_version: API version
            timeout: Request timeout in seconds
        """
        self.api_key = api_key
        self.api_endpoint = api_endpoint
        self.model_name = model_name
        self.api_version = api_version
        self.timeout = timeout
        
        logger.info(f"Initializing Azure AI Foundry client with endpoint: {api_endpoint}")
        
        try:
            # Initialize the client using API key authentication
            self.client = AIProjectClient(
                credential=DefaultAzureCredential(),
                endpoint=api_endpoint
            )
            logger.info("Azure AI Foundry client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Azure AI Foundry client: {str(e)}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def create_agent(
        self,
        name: str,
        description: Optional[str] = None,
        instructions: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None
    ) -> Agent:
        """
        Create an AI agent.
        
        Args:
            name: Agent name
            description: Agent description
            instructions: System instructions for the agent
            tools: List of tools available to the agent
            
        Returns:
            Created Agent object
        """
        logger.info(f"Creating agent: {name}")
        
        try:
            agent = self.client.agents.create_agent(
                model=self.model_name,
                name=name,
                description=description or f"Agent: {name}",
                instructions=instructions or f"You are a helpful assistant named {name}.",
                tools=tools or []
            )
            logger.info(f"Agent created successfully with ID: {agent.id}")
            return agent
        except Exception as e:
            logger.error(f"Failed to create agent: {str(e)}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """
        Get an existing agent by ID.
        
        Args:
            agent_id: Agent ID
            
        Returns:
            Agent object or None if not found
        """
        logger.info(f"Fetching agent: {agent_id}")
        
        try:
            agent = self.client.agents.get_agent(agent_id)
            logger.info(f"Agent retrieved successfully: {agent.id}")
            return agent
        except Exception as e:
            logger.error(f"Failed to get agent {agent_id}: {str(e)}")
            return None
    
    @retry_on_error(max_retries=3, delay=1.0)
    def create_thread(self) -> AgentThread:
        """
        Create a new conversation thread.
        
        Returns:
            Created AgentThread object
        """
        logger.info("Creating new thread")
        
        try:
            thread = self.client.agents.create_thread()
            logger.info(f"Thread created successfully with ID: {thread.id}")
            return thread
        except Exception as e:
            logger.error(f"Failed to create thread: {str(e)}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def send_message(
        self,
        agent_id: str,
        thread_id: str,
        message: str
    ) -> str:
        """
        Send a message to an agent within a thread.
        
        Args:
            agent_id: Agent ID
            thread_id: Thread ID
            message: User message
            
        Returns:
            Agent response message
        """
        logger.info(f"Sending message to agent {agent_id} in thread {thread_id}")
        logger.debug(f"Message content: {message}")
        
        try:
            # Add message to thread
            self.client.agents.create_message(
                thread_id=thread_id,
                role="user",
                content=message
            )
            logger.debug("Message added to thread")
            
            # Run the agent
            run = self.client.agents.create_run(
                thread_id=thread_id,
                assistant_id=agent_id
            )
            logger.debug(f"Run created with ID: {run.id}")
            
            # Wait for run to complete
            run = self._wait_for_run_completion(thread_id, run.id)
            logger.debug(f"Run completed with status: {run.status}")
            
            # Get the response
            response = self._get_last_message(thread_id)
            logger.info("Message processed successfully")
            
            return response
        except Exception as e:
            logger.error(f"Failed to send message: {str(e)}")
            raise
    
    def _wait_for_run_completion(
        self,
        thread_id: str,
        run_id: str,
        max_wait_time: Optional[int] = None
    ) -> Any:
        """
        Wait for a run to complete.
        
        Args:
            thread_id: Thread ID
            run_id: Run ID
            max_wait_time: Maximum wait time in seconds
            
        Returns:
            Completed run object
        """
        max_wait = max_wait_time or self.timeout
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            run = self.client.agents.get_run(thread_id, run_id)
            
            if run.status in ["completed", "failed", "cancelled"]:
                return run
            
            logger.debug(f"Run status: {run.status}, waiting...")
            time.sleep(1)
        
        raise TimeoutError(f"Run {run_id} did not complete within {max_wait} seconds")
    
    def _get_last_message(self, thread_id: str) -> str:
        """
        Get the last assistant message from a thread.
        
        Args:
            thread_id: Thread ID
            
        Returns:
            Last assistant message content
        """
        messages = self.client.agents.list_messages(thread_id)
        
        for message in messages:
            if message.role == "assistant":
                # Extract text content
                if hasattr(message, 'content') and message.content:
                    if isinstance(message.content, list) and len(message.content) > 0:
                        content = message.content[0]
                        if hasattr(content, 'text'):
                            return content.text
                        elif isinstance(content, str):
                            return content
                return str(message.content)
        
        return "No response received"
    
    def get_thread_history(self, thread_id: str) -> List[Dict[str, str]]:
        """
        Get conversation history from a thread.
        
        Args:
            thread_id: Thread ID
            
        Returns:
            List of messages with role and content
        """
        logger.info(f"Fetching thread history for: {thread_id}")
        
        try:
            messages = self.client.agents.list_messages(thread_id)
            history = []
            
            for message in messages:
                content = ""
                if hasattr(message, 'content') and message.content:
                    if isinstance(message.content, list) and len(message.content) > 0:
                        msg_content = message.content[0]
                        if hasattr(msg_content, 'text'):
                            content = msg_content.text
                        elif isinstance(msg_content, str):
                            content = msg_content
                    elif isinstance(message.content, str):
                        content = message.content
                
                history.append({
                    "role": message.role,
                    "content": content,
                    "timestamp": getattr(message, 'created_at', 'N/A')
                })
            
            logger.info(f"Retrieved {len(history)} messages from thread")
            return history
        except Exception as e:
            logger.error(f"Failed to get thread history: {str(e)}")
            return []
    
    def delete_thread(self, thread_id: str) -> bool:
        """
        Delete a thread (cleanup).
        
        Args:
            thread_id: Thread ID
            
        Returns:
            Success status
        """
        logger.info(f"Deleting thread: {thread_id}")
        
        try:
            self.client.agents.delete_thread(thread_id)
            logger.info(f"Thread deleted successfully: {thread_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete thread: {str(e)}")
            return False