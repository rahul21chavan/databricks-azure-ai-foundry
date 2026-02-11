import pytest
import logging
from unittest.mock import Mock, patch, MagicMock
from src.azure_ai_client import AzureAIFoundryClient, retry_on_error
import time

logger = logging.getLogger(__name__)


class TestAzureAIFoundryClient:
    """Test suite for AzureAIFoundryClient"""
    
    @pytest.fixture
    def mock_client(self):
        """Create a mock Azure AI client"""
        with patch('src.azure_ai_client.AIProjectClient'):
            client = AzureAIFoundryClient(
                api_key="test-key",
                api_endpoint="https://test.openai.azure.com",
                model_name="gpt-4-turbo"
            )
            return client
    
    def test_client_initialization(self, mock_client):
        """Test client initialization"""
        assert mock_client.api_key == "test-key"
        assert mock_client.api_endpoint == "https://test.openai.azure.com"
        assert mock_client.model_name == "gpt-4-turbo"
    
    @patch('src.azure_ai_client.AIProjectClient')
    def test_create_agent(self, mock_client_class):
        """Test agent creation"""
        mock_agent = Mock()
        mock_agent.id = "test-agent-123"
        
        mock_client_instance = Mock()
        mock_client_instance.agents.create_agent.return_value = mock_agent
        mock_client_class.return_value = mock_client_instance
        
        client = AzureAIFoundryClient(
            api_key="test-key",
            api_endpoint="https://test.openai.azure.com",
            model_name="gpt-4-turbo"
        )
        client.client = mock_client_instance
        
        agent = client.create_agent(
            name="TestAgent",
            description="Test agent",
            instructions="Test instructions"
        )
        
        assert agent.id == "test-agent-123"
    
    @patch('src.azure_ai_client.AIProjectClient')
    def test_create_thread(self, mock_client_class):
        """Test thread creation"""
        mock_thread = Mock()
        mock_thread.id = "test-thread-456"
        
        mock_client_instance = Mock()
        mock_client_instance.agents.create_thread.return_value = mock_thread
        mock_client_class.return_value = mock_client_instance
        
        client = AzureAIFoundryClient(
            api_key="test-key",
            api_endpoint="https://test.openai.azure.com",
            model_name="gpt-4-turbo"
        )
        client.client = mock_client_instance
        
        thread = client.create_thread()
        
        assert thread.id == "test-thread-456"


class TestRetryDecorator:
    """Test suite for retry decorator"""
    
    def test_retry_on_success(self):
        """Test retry decorator succeeds on first try"""
        call_count = 0
        
        @retry_on_error(max_retries=3, delay=0.1)
        def test_func():
            nonlocal call_count
            call_count += 1
            return "success"
        
        result = test_func()
        
        assert result == "success"
        assert call_count == 1
    
    def test_retry_on_failure_then_success(self):
        """Test retry decorator retries and eventually succeeds"""
        call_count = 0
        
        @retry_on_error(max_retries=3, delay=0.1)
        def test_func():
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ValueError("Test error")
            return "success"
        
        result = test_func()
        
        assert result == "success"
        assert call_count == 2
    
    def test_retry_exhaustion(self):
        """Test retry decorator exhausts retries"""
        call_count = 0
        
        @retry_on_error(max_retries=3, delay=0.1)
        def test_func():
            nonlocal call_count
            call_count += 1
            raise ValueError("Persistent error")
        
        with pytest.raises(ValueError):
            test_func()
        
        assert call_count == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])