# Testing Guide for OpenAI Wrapper

This guide helps you test the OpenAI wrapper to ensure it's working correctly.

## Quick Test

Run the validation script to check your setup:

```bash
./validate.py
```

This checks:
- Python version
- Dependencies installed
- Pricing table available
- Environment variables set
- OTLP endpoint reachable
- Module imports working
- Cost calculation functioning

## Unit Testing

### Test 1: Pricing Calculator

```python
from pricing import get_pricing_calculator

calculator = get_pricing_calculator()

# Test known model
cost = calculator.calculate_cost('gpt-3.5-turbo', 1000, 500)
print(f"Cost: ${cost}")  # Should be ~$0.0012

# Test model normalization
cost1 = calculator.calculate_cost('gpt-4-0613', 1000, 500)
cost2 = calculator.calculate_cost('gpt-4', 1000, 500)
assert cost1 == cost2, "Model normalization failed"

print("✓ Pricing calculator tests passed")
```

### Test 2: Import and Initialization

```python
import openai_wrapper as openai

# Check classes exist
assert hasattr(openai, 'OpenAI')
assert hasattr(openai, 'AsyncOpenAI')

# Check can instantiate (doesn't require API key)
import os
os.environ['OPENAI_API_KEY'] = 'test-key'
client = openai.OpenAI()

print("✓ Import and initialization tests passed")
```

### Test 3: Telemetry Initialization

```python
import openai_wrapper

# Initialize telemetry
openai_wrapper._initialize_telemetry()

# Check tracer exists
tracer = openai_wrapper._get_tracer()
assert tracer is not None

print("✓ Telemetry initialization tests passed")
```

## Integration Testing

### Prerequisites

1. Start the AI Development Insight Stack:
   ```bash
   cd ../../..
   docker compose up -d
   ```

2. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY='sk-...'
   ```

### Test 4: Live API Call with Telemetry

```python
import openai_wrapper as openai
import time

# Create client
client = openai.OpenAI()

# Make a simple request
print("Making API call...")
start = time.time()

response = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[{"role": "user", "content": "Say 'test successful'"}],
    max_tokens=10
)

duration = time.time() - start

# Verify response
assert response.choices[0].message.content
assert response.usage.total_tokens > 0

print(f"✓ API call successful ({duration:.2f}s)")
print(f"  Response: {response.choices[0].message.content}")
print(f"  Tokens: {response.usage.total_tokens}")

# Wait for telemetry to be sent (batched)
print("Waiting for telemetry to be sent...")
time.sleep(15)

print("✓ Check Grafana for telemetry data: http://localhost:3000")
```

### Test 5: Error Handling

```python
import openai_wrapper as openai

client = openai.OpenAI(api_key='invalid-key')

try:
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "test"}]
    )
    print("✗ Should have raised authentication error")
except openai.AuthenticationError as e:
    print(f"✓ Error handling works: {type(e).__name__}")

print("✓ Check Grafana for error telemetry")
```

### Test 6: Async API Call

```python
import asyncio
import openai_wrapper as openai

async def test_async():
    client = openai.AsyncOpenAI()

    response = await client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "Hello async"}],
        max_tokens=10
    )

    assert response.choices[0].message.content
    print(f"✓ Async call successful: {response.choices[0].message.content}")

asyncio.run(test_async())
```

## Verifying Telemetry in Grafana

1. Open Grafana: http://localhost:3000
2. Login: admin / admin
3. Navigate to "Explore"
4. Select "Tempo" data source
5. Query for traces with: `{service.name="openai-api"}`

You should see traces with:
- Operation name: `openai.chat.completions.create`
- Attributes:
  - `ai.cost.model`: gpt-3.5-turbo
  - `ai.cost.input_tokens`: ~15
  - `ai.cost.output_tokens`: ~5
  - `ai.cost.total_cost`: ~0.00002
  - `duration_ms`: ~500

## Verifying Metrics in Prometheus

1. Navigate to "Explore" in Grafana
2. Select "Prometheus" data source
3. Query: `ai_dev_insight_duration_ms`
4. You should see metrics for your API calls

## Performance Testing

Test that wrapper overhead is minimal:

```python
import openai_wrapper as openai
import openai as openai_original
import time

# Test wrapped version
client = openai.OpenAI()
start = time.time()
for i in range(5):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "hi"}],
        max_tokens=5
    )
wrapped_time = time.time() - start

# Test original version (if you have it installed)
# client_orig = openai_original.OpenAI()
# start = time.time()
# for i in range(5):
#     response = client_orig.chat.completions.create(...)
# original_time = time.time() - start

# overhead = wrapped_time - original_time
# print(f"Overhead: {overhead:.2f}s over 5 requests")
# print(f"Per-request overhead: {overhead/5*1000:.1f}ms")

# Should be < 5ms per request
```

## Troubleshooting Tests

### Test fails: "Module not found"

Install dependencies:
```bash
pip install -r requirements.txt
```

### Test fails: "Connection refused" to OTLP endpoint

Start the OTEL Collector:
```bash
docker compose up -d otel-collector
```

### Test fails: "Authentication error" with valid key

Check your API key is set correctly:
```bash
echo $OPENAI_API_KEY
```

### Telemetry not appearing in Grafana

1. Check collector logs:
   ```bash
   docker compose logs otel-collector
   ```

2. Wait 15 seconds (spans are batched)

3. Check Prometheus metrics:
   ```bash
   curl http://localhost:9464/metrics | grep ai_dev_insight
   ```

## Automated Test Suite

Run all tests at once:

```bash
# Run validation
./validate.py

# Run example (includes multiple test cases)
python example.py

# Check Grafana
echo "Check telemetry at: http://localhost:3000"
```

## CI/CD Testing

For continuous integration, use pytest:

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run tests
pytest tests/
```

(Note: Test directory not yet created - add as needed)

## Expected Results

After running all tests, you should see:

1. **In Console**:
   - All validation checks pass (✓)
   - API calls successful
   - Token counts displayed
   - Costs calculated

2. **In Grafana**:
   - Traces in Tempo
   - Metrics in Prometheus
   - Logs in Loki (if errors occurred)

3. **Performance**:
   - Wrapper overhead < 5ms per request
   - No memory leaks
   - Thread-safe concurrent requests

## Next Steps

Once testing is complete:

1. Integrate into your application
2. Set up production OTLP endpoint (with TLS)
3. Configure cost alerting (see pricing-table.yaml thresholds)
4. Create custom Grafana dashboards
5. Monitor usage patterns

## Support

If tests fail, check:
- README.md for configuration
- GitHub issues for known problems
- Docker logs for backend issues
- Grafana Explore for telemetry data
