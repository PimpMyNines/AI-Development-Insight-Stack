# Python OTLP Quick Start Guide

Get started with the Python OTLP client in 5 minutes.

## Installation

```bash
# 1. Navigate to the Python bridge directory
cd bridges/generic-otlp/python

# 2. Install dependencies
pip install -r requirements.txt
```

## Verify Setup

```bash
# Test OTLP connectivity (ensure stack is running first)
python test_connection.py

# If successful, you should see:
# ✓ Client initialized successfully
# ✓ Trace created successfully
# ✓ Metrics recorded successfully
# ✓ Telemetry flushed successfully
```

## Run Examples

```bash
# Run all examples
python example.py

# Run continuously (great for testing dashboards)
python example.py --continuous --interval 5
```

## Basic Integration

### Step 1: Import and Initialize

```python
from otlp_client import OTLPClient

client = OTLPClient(
    endpoint="http://localhost:4317",
    service_name="my-ai-tool",
    tool_name="claude-code",
    user_id="your.email@company.com",
    project_name="my-project"
)
```

### Step 2: Track AI Completions

```python
# After getting a response from your AI tool
client.track_completion(
    prompt="Your prompt here",
    response="AI response here",
    model="claude-3-opus",
    tokens_in=100,
    tokens_out=50,
    cost=0.015
)
```

### Step 3: Shutdown Gracefully

```python
# At the end of your application
client.shutdown()
```

## Environment Variables (Alternative)

```bash
# Set environment variables
export OTLP_ENDPOINT=http://localhost:4317
export SERVICE_NAME=my-ai-tool
export AI_TOOL_NAME=claude-code
export USER_ID=your.email@company.com
export PROJECT_NAME=my-project

# Create client from environment
python -c "
from otlp_client import create_client_from_env
client = create_client_from_env()
print('Client created from environment!')
"
```

## View Your Data

Once telemetry is sent:

1. **Grafana Dashboards**: http://localhost:3000
   - Username: `admin`
   - Password: `admin`
   - Navigate to "AI Tool Analytics" dashboard

2. **Prometheus Metrics**: http://localhost:9090
   - Query: `ai_completions_count`

3. **Tempo Traces**: http://localhost:3200
   - View traces in Grafana's Explore tab

## Common Use Cases

### Track OpenAI Completions

```python
import openai
from otlp_client import OTLPClient

client = OTLPClient(tool_name="openai-gpt4")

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
    cost=0.03 * (response.usage.total_tokens / 1000)
)
```

### Track Claude API Completions

```python
import anthropic
from otlp_client import OTLPClient

client = OTLPClient(tool_name="claude-api")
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
    cost=(message.usage.input_tokens * 0.015 / 1000) +
         (message.usage.output_tokens * 0.075 / 1000)
)
```

### Lightweight Token Tracking

```python
# When you don't have full prompt/response
client.track_tokens(
    input_tokens=150,
    output_tokens=75,
    model="gpt-4",
    operation_type="code"
)
```

## Troubleshooting

### Connection Refused

```bash
# Check if stack is running
docker ps | grep otel-collector

# If not, start the stack
cd ../..  # Back to project root
docker-compose up -d
```

### No Data in Grafana

```bash
# Wait 30 seconds for data to propagate
sleep 30

# Check Prometheus metrics
curl http://localhost:9090/api/v1/query?query=ai_completions_count

# Check collector logs
docker logs otel-collector | tail -20
```

### Import Errors

```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Or use a virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```

## Next Steps

- Read the full [README.md](README.md) for comprehensive documentation
- Explore [example.py](example.py) for more usage patterns
- Check the [OTEL Collector Config](../../../configs/otel/collector-config.yaml) for attribute schema
- View [Grafana Dashboards](../../../configs/grafana/provisioning/dashboards/) for visualization examples

## Need Help?

- Check the [main project README](../../../README.md)
- Review the [troubleshooting section](README.md#troubleshooting) in the full README
- Inspect collector logs: `docker logs otel-collector`
