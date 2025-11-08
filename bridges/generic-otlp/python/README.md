# Python OTLP Client for AI Development Insight Stack

Production-ready Python SDK for sending AI tool telemetry via OpenTelemetry Protocol (OTLP) to the AI Development Insight Stack.

## Features

- **Complete OpenTelemetry Integration**: Traces, metrics, and logs via OTLP
- **Thread-Safe**: Safe for concurrent usage in multi-threaded applications
- **Production-Ready**: Comprehensive error handling and graceful degradation
- **Flexible Configuration**: Environment variables, constructor args, or hybrid
- **Helper Functions**: Simple APIs for tracking completions, tokens, and costs
- **Session Tracking**: Built-in session statistics and cost aggregation
- **Type Hints**: Full type annotations for better IDE support
- **Well-Documented**: Comprehensive docstrings and examples

## Installation

### Prerequisites

- Python 3.8 or higher
- Running AI Development Insight Stack (OTEL Collector at `localhost:4317`)

### Install Dependencies

```bash
cd bridges/generic-otlp/python
pip install -r requirements.txt
```

Or install directly:

```bash
pip install opentelemetry-api==1.22.0 \
            opentelemetry-sdk==1.22.0 \
            opentelemetry-exporter-otlp-proto-grpc==1.22.0
```

## Quick Start

### Basic Usage

```python
from otlp_client import OTLPClient

# Initialize client
client = OTLPClient(
    endpoint="http://localhost:4317",
    service_name="my-ai-tool",
    tool_name="claude-code",
    tool_provider="anthropic",
    user_id="john.doe@company.com",
    project_name="my-project"
)

# Track an AI completion
client.track_completion(
    prompt="Write a Python function",
    response="def hello(): print('Hello!')",
    model="claude-3-opus",
    tokens_in=100,
    tokens_out=50,
    cost=0.015,
    latency_ms=1250.5
)

# Get session statistics
stats = client.get_session_stats()
print(f"Total cost: ${stats['total_cost']:.4f}")

# Gracefully shutdown
client.shutdown()
```

### Run the Example

```bash
# Run all examples
python example.py

# Run with custom endpoint
python example.py --endpoint http://otel-collector:4317

# Run continuously for testing
python example.py --continuous --interval 5

# View help
python example.py --help
```

## Configuration

### Method 1: Constructor Arguments

```python
client = OTLPClient(
    endpoint="http://localhost:4317",
    service_name="my-ai-tool",
    tool_name="claude-code",
    tool_provider="anthropic",
    tool_version="1.5.0",
    user_id="user@company.com",
    user_team="engineering",
    project_name="api-gateway",
    project_repository="github.com/company/api-gateway",
    environment="production",
    insecure=True,  # Set False for TLS
    timeout=10  # Export timeout in seconds
)
```

### Method 2: Environment Variables

```bash
# Required
export OTLP_ENDPOINT=http://localhost:4317
export SERVICE_NAME=my-ai-tool
export AI_TOOL_NAME=claude-code

# Recommended
export AI_TOOL_PROVIDER=anthropic
export AI_TOOL_VERSION=1.5.0
export USER_ID=user@company.com
export USER_TEAM=engineering
export PROJECT_NAME=api-gateway
export PROJECT_REPOSITORY=github.com/company/api-gateway
export ENVIRONMENT=production

# Optional
export OTLP_INSECURE=true
```

Then create client from environment:

```python
from otlp_client import create_client_from_env

client = create_client_from_env()
```

## API Reference

### OTLPClient

Main client class for AI tool telemetry.

#### `__init__(...)`

Initialize the OTLP client with configuration.

**Parameters:**
- `endpoint` (str): OTLP gRPC endpoint URL (default: "http://localhost:4317")
- `service_name` (str): Service identifier (default: "ai-dev-tool")
- `tool_name` (str): AI tool name (default: "generic-ai-tool")
- `tool_provider` (str, optional): Tool provider (auto-derived if not set)
- `tool_version` (str, optional): Tool version
- `user_id` (str, optional): User identifier
- `user_team` (str, optional): User's team
- `project_name` (str, optional): Project name
- `project_repository` (str, optional): Repository path
- `environment` (str): Environment (default: "development")
- `resource_attributes` (dict, optional): Additional resource attributes
- `insecure` (bool): Use insecure connection (default: True)
- `timeout` (int): Export timeout in seconds (default: 10)

#### `track_completion(...)`

Track a complete AI completion with full context.

**Parameters:**
- `prompt` (str): Input prompt text
- `response` (str): Generated response text
- `model` (str): Model identifier (e.g., "claude-3-opus")
- `tokens_in` (int): Number of input tokens
- `tokens_out` (int): Number of output tokens
- `cost` (float): Total cost in USD
- `latency_ms` (float, optional): Completion latency in milliseconds
- `completion_type` (str): Type of completion (default: "code")
- `request_id` (str, optional): Unique request identifier
- `session_id` (str, optional): Session identifier
- `additional_attributes` (dict, optional): Custom attributes

**Example:**
```python
client.track_completion(
    prompt="Write a function",
    response="def example(): pass",
    model="claude-3-opus",
    tokens_in=100,
    tokens_out=50,
    cost=0.015,
    latency_ms=1250.5,
    completion_type="code",
    request_id="req_123",
    session_id="session_456",
    additional_attributes={
        "code.language": "python",
        "user.preference": "concise"
    }
)
```

#### `track_tokens(...)`

Track token usage without full completion details.

**Parameters:**
- `input_tokens` (int): Number of input tokens
- `output_tokens` (int): Number of output tokens
- `model` (str): Model identifier
- `operation_type` (str): Operation type (default: "unknown")

**Example:**
```python
client.track_tokens(
    input_tokens=500,
    output_tokens=250,
    model="gpt-4",
    operation_type="chat"
)
```

#### `track_cost(...)`

Track cost without full completion details.

**Parameters:**
- `total_cost` (float): Total cost in USD
- `model` (str): Model identifier
- `operation_type` (str): Operation type (default: "unknown")

**Example:**
```python
client.track_cost(
    total_cost=0.0234,
    model="claude-3-sonnet",
    operation_type="embedding"
)
```

#### `trace_operation(...)`

Context manager for tracing custom operations.

**Parameters:**
- `operation_name` (str): Name of the operation/span
- `attributes` (dict, optional): Additional span attributes

**Example:**
```python
with client.trace_operation("data_preprocessing", {"data.size_mb": 10.5}) as span:
    # Your code here
    span.add_event("processing_started")
    process_data()
    span.add_event("processing_completed")
```

#### `get_session_stats()`

Get current session statistics.

**Returns:** Dictionary with session metrics:
- `total_cost`: Total cost in USD
- `total_completions`: Number of completions
- `total_input_tokens`: Total input tokens
- `total_output_tokens`: Total output tokens
- `total_tokens`: Total tokens (input + output)

**Example:**
```python
stats = client.get_session_stats()
print(f"Total cost: ${stats['total_cost']:.4f}")
print(f"Completions: {stats['total_completions']}")
```

#### `shutdown(timeout=30)`

Gracefully shutdown and flush all telemetry.

**Parameters:**
- `timeout` (int): Maximum wait time in seconds (default: 30)

**Example:**
```python
client.shutdown(timeout=10)
```

## Resource Attribute Schema

The client automatically sets these resource attributes following the OTEL collector schema:

### Required Attributes
- `service.name`: Service identifier
- `ai.tool.name`: AI tool name (lowercase recommended)

### Recommended Attributes
- `ai.tool.provider`: Tool provider (e.g., "anthropic", "github", "openai")
- `ai.tool.version`: Tool version string
- `user.id`: User identifier (hashed by collector for privacy)
- `user.team`: User's team or department
- `project.name`: Project/repository name
- `project.repository`: Full repository path
- `deployment.environment`: Environment (development/staging/production)

### Cost Tracking Attributes
- `ai.cost.model`: Model identifier
- `ai.cost.input_tokens`: Input token count
- `ai.cost.output_tokens`: Output token count
- `ai.cost.total_cost`: Total cost in USD

### Optional Attributes
- `ai.completion.type`: Completion type (code/chat/embedding)
- `ai.completion.latency_ms`: Latency in milliseconds
- `ai.request.id`: Unique request identifier
- `session.id`: Session identifier

## Advanced Usage

### Custom Tracing

```python
# Trace a complex operation
with client.trace_operation("model_training") as span:
    span.set_attribute("model.type", "neural_network")
    span.set_attribute("dataset.size", 10000)

    span.add_event("training_started")
    train_model()

    span.add_event("training_completed", {
        "epochs": 100,
        "final_accuracy": 0.95
    })
```

### Error Handling

```python
try:
    with client.trace_operation("risky_operation") as span:
        # Operation that might fail
        result = perform_operation()
        span.set_attribute("result", result)
except Exception as e:
    # Exception is automatically recorded in the span
    logger.error(f"Operation failed: {e}")
```

### Batch Processing

```python
# Process multiple completions efficiently
completions = get_ai_completions()

for completion in completions:
    client.track_completion(
        prompt=completion['prompt'],
        response=completion['response'],
        model=completion['model'],
        tokens_in=completion['tokens_in'],
        tokens_out=completion['tokens_out'],
        cost=completion['cost']
    )

# Flush immediately
client.shutdown(timeout=5)
```

### Integration with AI Frameworks

#### OpenAI Integration

```python
import openai
from otlp_client import OTLPClient

client = OTLPClient(
    tool_name="openai-codex",
    tool_provider="openai"
)

response = openai.ChatCompletion.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello"}]
)

client.track_completion(
    prompt="Hello",
    response=response.choices[0].message.content,
    model="gpt-4",
    tokens_in=response.usage.prompt_tokens,
    tokens_out=response.usage.completion_tokens,
    cost=calculate_cost(response.usage)
)
```

#### Anthropic Claude Integration

```python
import anthropic
from otlp_client import OTLPClient

client = OTLPClient(
    tool_name="claude-api",
    tool_provider="anthropic"
)

claude = anthropic.Anthropic()
message = claude.messages.create(
    model="claude-3-opus-20240229",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello"}]
)

client.track_completion(
    prompt="Hello",
    response=message.content[0].text,
    model="claude-3-opus",
    tokens_in=message.usage.input_tokens,
    tokens_out=message.usage.output_tokens,
    cost=calculate_cost(message.usage)
)
```

## Troubleshooting

### Issue: Connection Refused

**Symptom:** `Failed to initialize tracing: [Errno 61] Connection refused`

**Solution:**
1. Verify OTEL Collector is running: `docker ps | grep otel-collector`
2. Check endpoint configuration: `echo $OTLP_ENDPOINT`
3. Test connectivity: `curl -v http://localhost:4317`
4. Verify collector logs: `docker logs otel-collector`

### Issue: No Data in Grafana

**Symptom:** Client works but no data appears in dashboards

**Solution:**
1. Check collector is receiving data:
   ```bash
   docker logs otel-collector | grep "TracesExporter"
   ```

2. Verify Prometheus is scraping metrics:
   ```bash
   curl http://localhost:9090/api/v1/targets
   ```

3. Check Tempo has traces:
   ```bash
   curl http://localhost:3200/api/traces/<trace-id>
   ```

4. Inspect resource attributes in logs:
   ```python
   logging.basicConfig(level=logging.DEBUG)
   ```

### Issue: High Memory Usage

**Symptom:** Python process consuming excessive memory

**Solution:**
1. Reduce batch size in collector config
2. Call `shutdown()` regularly to flush buffers
3. Use shorter export intervals:
   ```python
   # Modify metric reader interval in otlp_client.py
   export_interval_millis=10000  # 10 seconds
   ```

### Issue: Slow Performance

**Symptom:** Application becomes slow when tracking telemetry

**Solution:**
1. Ensure you're using batch processors (enabled by default)
2. Use lightweight tracking methods:
   ```python
   # Instead of track_completion for every operation
   client.track_tokens(in_tokens, out_tokens, model)
   ```
3. Increase batch timeout in collector
4. Consider using HTTP endpoint (may be faster in some environments):
   ```python
   from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
   ```

### Issue: Missing Attributes

**Symptom:** Some attributes not appearing in Grafana

**Solution:**
1. Check collector attribute processor configuration
2. Verify attribute names match schema (case-sensitive)
3. Ensure attributes are set before span completion:
   ```python
   with client.trace_operation("op") as span:
       span.set_attribute("key", "value")  # Must be before context exit
   ```

### Issue: TLS/SSL Errors

**Symptom:** SSL certificate verification failures

**Solution:**
1. For testing, use insecure connection:
   ```python
   client = OTLPClient(endpoint="https://...", insecure=True)
   ```

2. For production, configure TLS properly:
   ```python
   from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

   exporter = OTLPSpanExporter(
       endpoint="https://otel-collector:4317",
       insecure=False,
       credentials=grpc.ssl_channel_credentials()
   )
   ```

## Testing

### Unit Tests (TODO)

```bash
pytest tests/
```

### Integration Test

```bash
# Start the stack
docker-compose up -d

# Wait for services to be ready
sleep 10

# Run example
python example.py

# Verify data in Grafana
open http://localhost:3000
```

### Load Testing

```bash
# Generate continuous telemetry
python example.py --continuous --interval 1

# Monitor collector performance
docker stats otel-collector
```

## Performance Considerations

- **Batching**: Telemetry is batched automatically (10s default)
- **Async Export**: Exports happen in background threads
- **Memory**: Minimal overhead (~10MB per client instance)
- **Network**: ~1-5KB per completion, compressed with gzip
- **CPU**: Negligible impact (<1% in typical usage)

## Best Practices

1. **Always call `shutdown()`**: Ensures all telemetry is flushed
2. **Reuse client instances**: Create once, use throughout application lifecycle
3. **Set meaningful attributes**: Helps with filtering and analysis
4. **Use appropriate signal types**: Traces for requests, metrics for aggregates
5. **Handle errors gracefully**: Don't let telemetry failures break your app
6. **Monitor collector health**: Set up alerts for collector issues
7. **Respect privacy**: Use hashed user IDs, avoid PII in prompts/responses

## Contributing

Contributions welcome! Please:
1. Follow PEP 8 style guide
2. Add type hints to all functions
3. Include docstrings for public APIs
4. Add tests for new features
5. Update this README for API changes

## License

Part of the AI Development Insight Stack project.

## Support

- **Documentation**: See main project README
- **Issues**: Report on GitHub
- **Discussions**: Use GitHub Discussions

## Related

- [AI Development Insight Stack](../../README.md)
- [OTEL Collector Configuration](../../configs/otel/collector-config.yaml)
- [Grafana Dashboards](../../configs/grafana/provisioning/dashboards/)
- [OpenTelemetry Python Docs](https://opentelemetry.io/docs/instrumentation/python/)
