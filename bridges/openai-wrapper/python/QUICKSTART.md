# OpenAI Wrapper - Quick Start Guide

Get up and running with OpenAI telemetry in 5 minutes.

## 1. Setup (One-Time)

```bash
cd bridges/openai-wrapper/python

# Run automated setup
./setup.sh

# OR manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## 2. Configure

Edit `.env`:

```bash
# Required
OPENAI_API_KEY=sk-your-actual-key-here

# Optional (defaults provided)
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
AI_TOOL_USER_ID=your.email@company.com
AI_TOOL_PROJECT_NAME=my-project
```

Load environment:

```bash
source .env  # or use direnv, dotenv, etc.
```

## 3. Start Backend

```bash
# From project root
cd ../../..
docker compose up -d
```

Wait 10 seconds for services to start.

## 4. Update Your Code

**Before:**
```python
import openai

client = openai.OpenAI()
response = client.chat.completions.create(...)
```

**After (ONE LINE CHANGE):**
```python
import openai_wrapper as openai  # <-- Only this changes!

client = openai.OpenAI()
response = client.chat.completions.create(...)
# Telemetry sent automatically!
```

## 5. Test

```bash
# Run example
python example.py

# Validate setup
./validate.py
```

## 6. View Telemetry

Open Grafana:
```bash
open http://localhost:3000
```

Login: `admin` / `admin`

Navigate to:
- **Explore** → **Tempo** → Search for `openai-api` traces
- **Explore** → **Prometheus** → Query `ai_dev_insight_duration_ms`

## Common Commands

```bash
# Setup
./setup.sh

# Validate
./validate.py

# Run example
python example.py

# Start backend
docker compose up -d    # from project root

# Stop backend
docker compose down     # from project root

# View logs
docker compose logs otel-collector
```

## Verify It's Working

1. **Run a request**:
   ```python
   import openai_wrapper as openai
   client = openai.OpenAI()
   response = client.chat.completions.create(
       model="gpt-3.5-turbo",
       messages=[{"role": "user", "content": "test"}]
   )
   ```

2. **Wait 15 seconds** (spans are batched)

3. **Check Grafana**:
   - Traces should appear in Tempo
   - Metrics should appear in Prometheus

4. **Look for**:
   - Model name: `gpt-3.5-turbo`
   - Token counts
   - Cost in USD
   - Request duration

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Import error | `pip install -r requirements.txt` |
| No telemetry | Check OTLP endpoint: `docker compose ps otel-collector` |
| No costs | Verify pricing table: `ls ../../../configs/pricing/pricing-table.yaml` |
| Auth error | Check `OPENAI_API_KEY` in `.env` |
| Connection refused | Start backend: `docker compose up -d` |

Run `./validate.py` to diagnose issues automatically.

## What Gets Tracked

Every API call captures:

| Attribute | Example | Description |
|-----------|---------|-------------|
| `ai.cost.model` | `gpt-3.5-turbo` | Model used |
| `ai.cost.input_tokens` | `1500` | Prompt tokens |
| `ai.cost.output_tokens` | `500` | Completion tokens |
| `ai.cost.total_cost` | `0.00305` | Cost in USD |
| `duration_ms` | `523.45` | Request time |
| `user.id` | `user@company.com` | From env var |
| `project.name` | `my-project` | From env var |

## File Reference

| File | Purpose | Use |
|------|---------|-----|
| `openai_wrapper.py` | Main wrapper | Import this |
| `pricing.py` | Cost calculator | Auto-loaded |
| `example.py` | Usage examples | Run to test |
| `validate.py` | Setup checker | Run to verify |
| `setup.sh` | Automated setup | Run once |
| `requirements.txt` | Dependencies | `pip install -r` |
| `.env.example` | Config template | Copy to `.env` |
| `README.md` | Full docs | Reference |
| `TESTING.md` | Test guide | Validation |

## Next Steps

1. ✓ Setup complete
2. ✓ Test with example
3. ✓ Verify in Grafana
4. → Integrate into your app
5. → Monitor costs
6. → Create dashboards
7. → Set up alerts

## Support

- Full docs: `README.md`
- Testing guide: `TESTING.md`
- Implementation details: `IMPLEMENTATION_SUMMARY.md`
- Validation: `./validate.py`
- Examples: `example.py`

## Tips

- **Cost tracking**: Set `AI_TOOL_PROJECT_NAME` per project
- **User attribution**: Set `AI_TOOL_USER_ID` per user
- **Performance**: Wrapper adds < 5ms overhead
- **Async**: Works with `AsyncOpenAI` too
- **Errors**: All exceptions captured automatically

Happy tracking!
