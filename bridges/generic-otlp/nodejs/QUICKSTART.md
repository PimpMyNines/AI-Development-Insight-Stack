# Quick Start Guide - Node.js/TypeScript OTLP Client

Get started with the Node.js/TypeScript OTLP client in 5 minutes.

## Prerequisites

- Node.js >= 18.0.0
- npm >= 9.0.0
- AI Development Insight Stack running

## Step 1: Start the Stack

```bash
# From the repository root
cd /path/to/AI-Development-Insight-Stack
docker-compose up -d
```

Verify services are running:
```bash
docker-compose ps
# All services should show "Up"
```

## Step 2: Install Dependencies

```bash
cd bridges/generic-otlp/nodejs
npm install
```

## Step 3: Build TypeScript

```bash
npm run build
```

## Step 4: Run the Example

```bash
npm run example
```

You should see output like:
```
╔════════════════════════════════════════════════════════════════╗
║   AI Development Insight Stack - OTLP Client Example         ║
╚════════════════════════════════════════════════════════════════╝

Configuration:
  Endpoint:    http://localhost:4317
  Service:     otlp-nodejs-example
  Tool:        claude-code (anthropic)
  ...

🚀 Initializing OTLP client...
✓ Client initialized successfully

=== Example 1: Basic Completion Tracking ===
✓ Tracked basic completion with trace, metrics, and logs

...

✅ All examples completed successfully!
```

## Step 5: View Data in Grafana

Open http://localhost:3000 (login: `admin`/`admin`)

### View Dashboards
1. Go to **Dashboards**
2. Select **AI Tool Cost Tracking**
3. See your telemetry data visualized

### Explore Traces
1. Go to **Explore**
2. Select **Tempo** data source
3. Search for service: `otlp-nodejs-example`
4. Click on any trace to see details

### Explore Metrics
1. Go to **Explore**
2. Select **Prometheus** data source
3. Try queries:
   - `ai_tokens_total` - Total tokens
   - `ai_cost_total` - Total costs
   - `rate(ai_tokens_total[5m])` - Token rate

### Explore Logs
1. Go to **Explore**
2. Select **Loki** data source
3. Filter by:
   - `{tool="claude-code"}`
   - `{service_name="otlp-nodejs-example"}`

## Step 6: Use in Your Application

### Install as Dependency

```bash
# Option 1: Copy to your project
cp -r bridges/generic-otlp/nodejs /your/project/packages/otlp-client

# Option 2: Publish to npm (if you have a registry)
npm publish
```

### Basic Usage

```typescript
import { OTLPClient } from '@ai-dev-insight/otlp-client';

// Initialize
const client = new OTLPClient({
  endpoint: 'http://localhost:4317',
  serviceName: 'my-app',
  toolName: 'claude-code',
  toolProvider: 'anthropic',
  userId: 'user@company.com',
  projectName: 'my-project'
});

await client.initialize();

// Track a completion
await client.trackCompletion({
  prompt: 'Your prompt',
  response: 'AI response',
  model: 'claude-3-opus',
  inputTokens: 100,
  outputTokens: 200,
  totalCost: 0.015
});

// Shutdown gracefully
await client.shutdown();
```

### With Environment Variables

Create `.env` file:
```bash
cp .env.example .env
# Edit .env with your values
```

Then use defaults:
```typescript
const client = new OTLPClient(); // Uses env vars
await client.initialize();
```

## Troubleshooting

### Connection Error

```
Error: connect ECONNREFUSED 127.0.0.1:4317
```

**Fix:**
1. Check stack is running: `docker-compose ps`
2. Restart if needed: `docker-compose restart otel-collector`
3. Check logs: `docker-compose logs otel-collector`

### Build Error

```bash
npm run clean
npm install
npm run build
```

### No Data in Grafana

1. Check OTLP collector logs:
   ```bash
   docker-compose logs -f otel-collector
   ```

2. Verify endpoint in code matches collector:
   ```typescript
   console.log(client.getConfig().endpoint);
   // Should be http://localhost:4317
   ```

3. Check Grafana data sources:
   - Configuration → Data Sources
   - Test each data source (Prometheus, Tempo, Loki)

## Next Steps

- Read the full [README.md](README.md) for comprehensive documentation
- Review [src/example.ts](src/example.ts) for 8 usage patterns
- See [API Reference](README.md#api-reference) for all methods
- Check [CHANGELOG.md](CHANGELOG.md) for version history

## Common Integration Patterns

### With Express.js

```typescript
import express from 'express';
import { OTLPClient } from '@ai-dev-insight/otlp-client';

const app = express();
const otlp = new OTLPClient({ serviceName: 'my-api' });
await otlp.initialize();

app.post('/api/chat', async (req, res) => {
  const { prompt } = req.body;

  // Call AI service
  const response = await callAIService(prompt);

  // Track telemetry
  await otlp.trackCompletion({
    prompt,
    response: response.text,
    model: response.model,
    inputTokens: response.usage.input_tokens,
    outputTokens: response.usage.output_tokens,
    totalCost: calculateCost(response)
  });

  res.json({ response: response.text });
});

// Graceful shutdown
process.on('SIGTERM', async () => {
  await otlp.shutdown();
  process.exit(0);
});
```

### With Async/Await Wrapper

```typescript
async function trackAICompletion(fn: () => Promise<AIResponse>) {
  const startTime = Date.now();

  try {
    const response = await otlp.trace('ai_completion', fn);
    const latency = Date.now() - startTime;

    await otlp.trackCompletion({
      prompt: response.prompt,
      response: response.text,
      model: response.model,
      inputTokens: response.usage.input_tokens,
      outputTokens: response.usage.output_tokens,
      totalCost: response.cost,
      latencyMs: latency
    });

    return response;
  } catch (error) {
    otlp.log('error', 'AI completion failed', {
      'error.message': error.message
    });
    throw error;
  }
}
```

### Batch Processing

```typescript
const completions = [];

for (const item of batchItems) {
  const response = await processWithAI(item);
  completions.push({
    prompt: item.prompt,
    response: response.text,
    model: 'claude-3-opus',
    inputTokens: response.usage.input_tokens,
    outputTokens: response.usage.output_tokens,
    totalCost: response.cost
  });
}

// Track all completions
for (const completion of completions) {
  await otlp.trackCompletion(completion);
}

console.log(`Tracked ${completions.length} completions`);
```

## Support

- **Documentation**: [README.md](README.md)
- **Examples**: [src/example.ts](src/example.ts)
- **Issues**: GitHub Issues
- **OTEL Docs**: https://opentelemetry.io/docs/instrumentation/js/

---

**Ready to go!** Start tracking your AI tool telemetry in production.
