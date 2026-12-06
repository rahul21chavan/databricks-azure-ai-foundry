# Databricks + Azure AI Foundry Integration

[![tests](https://github.com/rahul21chavan/databricks-azure-ai-foundry/actions/workflows/tests.yml/badge.svg)](https://github.com/rahul21chavan/databricks-azure-ai-foundry/actions/workflows/tests.yml)

A production-ready template for integrating Databricks Jobs with Azure AI Foundry Agents and Thread-based conversations.

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    DATABRICKS WORKFLOW                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────────────────────────────────────────────��────┐  │
│  │  Notebook 1: LLM Invoker                             │  │
│  │  - llm_invoker() function                            │  │
│  │  - Job orchestration                                 │  │
│  │  - Triggers AI requests                              │  │
│  └──────────────────┬───────────────────────────────────┘  │
│                     │                                       │
│                     │ Calls/Imports                         │
│                     ▼                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Notebook 2 / Python Module: Azure AI Handler        │  │
│  │  - azure_ai_client.py                                │  │
│  │  - Initialize Azure AI Foundry connection            │  │
│  │  - Agent creation & management                       │  │
│  │  - Thread management                                 │  │
│  │  - Message handling                                  │  │
│  └──────────────────┬───────────────────────────────────┘  │
│                     │                                       │
└─────────────────────┼─────────��─────────────────────────────┘
                      │
                      │ API Calls
                      ▼
        ┌─────────────────────────────────────┐
        │  AZURE AI FOUNDRY                   │
        │  - Agents                           │
        │  - Threads                          │
        │  - Messages                         │
        │  - LLM Models                       │
        └─────────────────────────────────────┘
```

## 📋 Directory Structure

```
databricks-azure-ai-foundry-integration/
├── config/
│   └── config.py                          # Configuration management
├── src/
│   ├── azure_ai_client.py                 # Azure AI client
│   └── llm_invoker.py                     # LLM invoker interface
├── notebooks/
│   ├── notebook_1_llm_invoker.py          # Databricks Job entry point
│   └── notebook_2_azure_ai_handler.py     # Azure AI logic
├── tests/
│   └── test_azure_ai_client.py            # Unit tests
├── .env.example                           # Environment variables template
├── requirements.txt                       # Python dependencies
├── README.md                              # This file
└── .gitignore                             # Git ignore rules
```

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8+
- Databricks workspace with job capabilities
- Azure AI Foundry account with API key
- pip package manager

### 2. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/databricks-azure-ai-foundry-integration.git
cd databricks-azure-ai-foundry-integration

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your credentials
```

### 3. Configure Environment Variables

Create a `.env` file with your credentials:

```env
# Azure AI Foundry
AZURE_AI_API_KEY=your-api-key
AZURE_AI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_AI_MODEL=gpt-4-turbo
AZURE_AI_TIMEOUT=300

# Databricks
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=your-token
```

### 4. Configure Databricks

1. **Upload files to Databricks workspace:**
   ```bash
   databricks workspace import-dir ./notebooks /Users/your-email/ai-integration
   ```

2. **Update notebook paths** in `notebook_1_llm_invoker.py` and `notebook_2_azure_ai_handler.py`

3. **Create Databricks job:**
   - Job type: Notebook
   - Notebook path: `/Users/your-email/ai-integration/notebook_1_llm_invoker`
   - Parameters: `prompt`, `agent_name` (optional)

### 5. Run Locally (Testing)

```bash
# Set environment variables
export AZURE_AI_API_KEY="your-key"
export AZURE_AI_ENDPOINT="https://your-resource.openai.azure.com/"
export AZURE_AI_MODEL="gpt-4-turbo"
export DATABRICKS_HOST="https://your-workspace.cloud.databricks.com"
export DATABRICKS_TOKEN="your-token"

# Run tests
pytest tests/ -v

# Run example
python -m notebooks.notebook_1_llm_invoker
```

## 📖 Usage Examples

### Example 1: Simple LLM Invocation

```python
from src.llm_invoker import LLMInvoker

invoker = LLMInvoker()
agent_id = invoker.setup_agent("MyAgent", "A helpful assistant")
thread_id = invoker.start_conversation()

result = invoker.invoke("What is machine learning?")
print(result['response'])
```

### Example 2: Continuous Conversation

```python
from src.llm_invoker import LLMInvoker

invoker = LLMInvoker()
invoker.setup_agent("ChatBot", "Conversational assistant")
invoker.start_conversation()

# First message
result1 = invoker.invoke("Hello, how are you?")
print(result1['response'])

# Follow-up message
result2 = invoker.invoke("Can you explain machine learning?")
print(result2['response'])

# Get history
history = invoker.get_conversation_history()
for msg in history:
    print(f"{msg['role']}: {msg['content']}")

invoker.cleanup()
```

### Example 3: Databricks Job Parameter

In your Databricks job configuration:

```json
{
  "notebook_task": {
    "notebook_path": "/Users/email/ai-integration/notebook_1_llm_invoker",
    "base_parameters": {
      "prompt": "Analyze the sales trends",
      "agent_name": "DataAnalyst"
    }
  }
}
```

## 🔑 Key Components

### Config Management (`config/config.py`)

- **AzureAIConfig**: Azure credentials and settings
- **DatabricksConfig**: Databricks workspace settings
- **LogConfig**: Logging configuration
- **AppConfig**: Main configuration aggregator

All configurations load from environment variables for security.

### Azure AI Client (`src/azure_ai_client.py`)

Core client handling:
- Agent creation and management
- Thread creation and management
- Message sending and retrieval
- Conversation history
- Automatic retry logic with exponential backoff

### LLM Invoker (`src/llm_invoker.py`)

High-level interface providing:
- `setup_agent()`: Initialize an AI agent
- `start_conversation()`: Create a conversation thread
- `invoke()`: Send a prompt and get response
- `get_conversation_history()`: Retrieve message history
- `cleanup()`: Delete threads and free resources

## 🛡️ Error Handling & Logging

### Logging

All components include comprehensive logging:

```python
logger.info("Agent setup completed")
logger.warning("Retry attempt 1 failed")
logger.error("Failed to create thread: connection timeout")
logger.debug("Sending message to API")
```

### Automatic Retry

The `@retry_on_error` decorator handles transient failures:

```python
@retry_on_error(max_retries=3, delay=1.0)
def send_message(...):
    # Automatically retries with exponential backoff
    pass
```

### Error Response Format

All functions return structured error responses:

```python
{
    "status": "error",
    "error": "Detailed error message",
    "response": None
}
```

## 📊 Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov=config

# Run specific test
pytest tests/test_azure_ai_client.py::TestAzureAIFoundryClient::test_client_initialization -v
```

## 🔐 Security Best Practices

1. **Never commit `.env` file** - Use `.env.example` as template
2. **Use Databricks secrets** for production:
   ```python
   api_key = dbutils.secrets.get(scope="ai-foundry", key="api-key")
   ```
3. **Rotate API keys regularly**
4. **Use least-privilege access** for service accounts
5. **Enable audit logging** in Azure AI Foundry

## 📈 Production Considerations

### Scaling

- Use **Databricks clusters** for parallel job execution
- Implement **thread pooling** for concurrent invocations
- Cache **agent instances** if reusing same agents

### Monitoring

```python
# Log key metrics
logger.info(f"Response time: {end_time - start_time}s")
logger.info(f"Token usage: {result.get('token_usage', 'N/A')}")
```

### Cost Optimization

- Reuse threads when possible
- Cache frequently-used agent configurations
- Set appropriate timeout values
- Monitor API call frequency

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature/my-feature`
5. Submit pull request

## 📝 License

MIT License - See LICENSE file for details

## 💬 Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review error logs for diagnostics

## 🔄 Workflow Example

```
User Input
    ↓
Databricks Job triggered with prompt
    ↓
Notebook 1 (llm_invoker) receives request
    ↓
Initialize LLMInvoker
    ↓
Setup Agent via Azure AI Foundry
    ↓
Create Thread
    ↓
Send Message to Agent
    ↓
Wait for Agent Response
    ↓
Return Response to Notebook 1
    ↓
Log Result to Delta Table (optional)
    ↓
Cleanup Resources
    ↓
Job Completes
```

---

**Version**: 1.0.0  
**Last Updated**: 2026-02-11  
**Maintainer**: Your Team