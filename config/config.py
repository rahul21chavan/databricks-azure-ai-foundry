import os
from dataclasses import dataclass
from typing import Optional
import logging

logger = logging.getLogger(__name__)


@dataclass
class AzureAIConfig:
    """Configuration for Azure AI Foundry"""
    api_key: str
    api_endpoint: str
    model_name: str
    api_version: str = "2024-05-01-preview"
    timeout: int = 300
    max_retries: int = 3

    @classmethod
    def from_env(cls) -> "AzureAIConfig":
        """Load configuration from environment variables"""
        required_vars = {
            'AZURE_AI_API_KEY': 'api_key',
            'AZURE_AI_ENDPOINT': 'api_endpoint',
            'AZURE_AI_MODEL': 'model_name',
        }
        
        optional_vars = {
            'AZURE_AI_API_VERSION': 'api_version',
            'AZURE_AI_TIMEOUT': 'timeout',
            'AZURE_AI_MAX_RETRIES': 'max_retries',
        }
        
        config_dict = {}
        
        # Load required variables
        for env_var, config_key in required_vars.items():
            value = os.getenv(env_var)
            if not value:
                raise ValueError(f"Missing required environment variable: {env_var}")
            config_dict[config_key] = value
        
        # Load optional variables
        for env_var, config_key in optional_vars.items():
            value = os.getenv(env_var)
            if value:
                if config_key in ('timeout', 'max_retries'):
                    config_dict[config_key] = int(value)
                else:
                    config_dict[config_key] = value
        
        return cls(**config_dict)


@dataclass
class DatabricksConfig:
    """Configuration for Databricks"""
    workspace_url: str
    token: str
    cluster_id: Optional[str] = None

    @classmethod
    def from_env(cls) -> "DatabricksConfig":
        """Load configuration from environment variables"""
        workspace_url = os.getenv('DATABRICKS_HOST')
        token = os.getenv('DATABRICKS_TOKEN')
        cluster_id = os.getenv('DATABRICKS_CLUSTER_ID')
        
        if not workspace_url or not token:
            raise ValueError("Missing Databricks credentials in environment variables")
        
        return cls(
            workspace_url=workspace_url,
            token=token,
            cluster_id=cluster_id
        )


@dataclass
class LogConfig:
    """Configuration for logging"""
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    @classmethod
    def from_env(cls) -> "LogConfig":
        """Load configuration from environment variables"""
        log_level = os.getenv('LOG_LEVEL', 'INFO')
        return cls(log_level=log_level)


class AppConfig:
    """Main application configuration"""
    
    def __init__(self):
        self.azure_ai = AzureAIConfig.from_env()
        self.databricks = DatabricksConfig.from_env()
        self.logging = LogConfig.from_env()
    
    @staticmethod
    def setup_logging():
        """Setup logging configuration"""
        log_config = LogConfig.from_env()
        logging.basicConfig(
            level=getattr(logging, log_config.log_level),
            format=log_config.log_format
        )