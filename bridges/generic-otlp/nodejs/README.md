# AI Development Insight Stack - Node.js/TypeScript OTLP Client

Production-ready OpenTelemetry client for sending AI tool telemetry (traces, metrics, logs) to the AI Development Insight Stack via OTLP gRPC protocol.

## Features

- **Full OpenTelemetry Support**: Traces, metrics, and logs
- **OTLP gRPC Exporter**: Efficient binary protocol with automatic batching
- **TypeScript First**: Complete type safety with full TypeScript support
- **Production Ready**: Graceful error handling, configurable exporters, robust shutdown
- **Easy Integration**: Simple API for tracking completions, tokens, costs
- **Flexible Configuration**: Environment variables or programmatic configuration
- **Comprehensive Examples**: 8 working examples demonstrating all features

## Installation

### Prerequisites

- Node.js >= 18.0.0
- npm >= 9.0.0
- AI Development Insight Stack running (OTLP collector at `localhost:4317`)

### Install Dependencies

```bash
cd bridges/generic-otlp/nodejs
npm install
```

### Build TypeScript

```bash
npm run build
```

This compiles TypeScript to JavaScript in the `dist/` directory.

## Quick Start

### 1. Start the AI Development Insight Stack

```bash
# From the repository root
docker-compose up -d
```

Verify services are running:
- OTLP Collector: `localhost:4317` (gRPC) and `localhost:4318` (HTTP)
- Grafana: http://localhost:3000
- Prometheus: http://localhost:9090

### 2. Run the Example

```bash
npm run example
```

This runs the comprehensive example that demonstrates all features.

### 3. View Telemetry in Grafana

Open Grafana at http://localhost:3000 (default credentials: `admin`/`admin`)

Navigate to:
- **Dashboards** → AI Tool Cost Tracking
- **Explore** → Select Tempo (traces), Prometheus (metrics), or Loki (logs)

## Usage

### Basic Example

```typescript
import { OTLPClient } from '@ai-dev-insight/otlp-client';

// Initialize client
const client = new OTLPClient({
  endpoint: 'http://localhost:4317',
  serviceName: 'my-ai-app',
  toolName: 'claude-code',
  toolProvider: 'anthropic',
  userId: 'user@company.com',
  projectName: 'my-project'
});

await client.initialize();

// Track an AI completion
await client.trackCompletion({
  prompt: 'Write a function to calculate fibonacci',
  response: 'function fibonacci(n) { ... }',
  model: 'claude-3-opus',
  inputTokens: 100,
  outputTokens: 200,
  totalCost: 0.015,
  completionType: 'code',
  latencyMs: 1500
});

// Graceful shutdown
await client.shutdown();
```

### Track Tokens Only

```typescript
await client.trackTokens({
  inputTokens: 500,
  outputTokens: 1000,
  model: 'claude-3-opus',
  operationType: 'embedding'
});
```

### Track Cost Only

```typescript
await client.trackCost({
  totalCost: 0.125,
  model: 'claude-3-opus',
  operationType: 'batch_processing',
  inputTokens: 5000,
  outputTokens: 2500
});
```

### Custom Trace Spans

```typescript
const result = await client.trace('process_data', async () => {
  // Your code here
  return processedData;
}, {
  'data.size': dataSize,
  'operation.type': 'processing'
});
```

### Logging

```typescript
client.log('info', 'AI completion successful', {
  'ai.cost.model': 'claude-3-opus',
  'completion.duration_ms': 1500
});

client.log('error', 'AI completion failed', {
  'error.type': 'timeout',
  'error.message': 'Request timed out'
});
```

## Configuration

### Environment Variables

All configuration can be provided via environment variables:

```bash
# OTLP Endpoint
export OTLP_ENDPOINT=http://localhost:4317

# Service Configuration
export SERVICE_NAME=my-ai-app
export SERVICE_VERSION=1.0.0
export ENVIRONMENT=production

# AI Tool Configuration
export AI_TOOL_NAME=claude-code
export AI_TOOL_PROVIDER=anthropic
export AI_TOOL_VERSION=1.5.0

# User Configuration
export USER_ID=user@company.com
export USER_TEAM=engineering

# Project Configuration
export PROJECT_NAME=my-project
export PROJECT_REPOSITORY=github.com/company/my-project

# Debug Mode
export DEBUG=true
```

### Programmatic Configuration

```typescript
const client = new OTLPClient({
  endpoint: 'http://localhost:4317',
  serviceName: 'my-ai-app',
  serviceVersion: '1.0.0',
  environment: 'production',
  toolName: 'claude-code',
  toolProvider: 'anthropic',
  toolVersion: '1.5.0',
  userId: 'user@company.com',
  userTeam: 'engineering',
  projectName: 'my-project',
  projectRepository: 'github.com/company/my-project',
  debug: true,
  customAttributes: {
    'custom.key': 'custom.value'
  }
});
```

## Resource Attribute Schema

The client follows the standard resource attribute schema expected by the OTLP collector:

### Required Attributes

- `service.name`: Name of the service (e.g., "ai-dev-tool")
- `ai.tool.name`: Name of the AI tool (e.g., "claude-code", "github-copilot")

### Recommended Attributes

- `ai.tool.provider`: Provider of the tool (e.g., "anthropic", "github", "openai")
- `ai.tool.version`: Version of the tool
- `user.id`: Unique identifier for the user (hashed by collector for privacy)
- `user.team`: Team or department
- `project.name`: Name of the project/repository
- `project.repository`: Full repository path
- `deployment.environment`: Environment (development, staging, production)

### Cost Tracking Attributes

- `ai.cost.model`: Model used (e.g., "claude-3-opus", "gpt-4")
- `ai.cost.input_tokens`: Number of input tokens consumed
- `ai.cost.output_tokens`: Number of output tokens generated
- `ai.cost.total_cost`: Total cost in USD

### Optional Attributes

- `ai.completion.type`: Type of completion (chat, code, embedding)
- `ai.completion.latency_ms`: Completion latency in milliseconds
- `ai.request.id`: Unique request identifier
- `session.id`: User session identifier

## API Reference

### OTLPClient

#### Constructor

```typescript
constructor(config?: OTLPClientConfig)
```

Creates a new OTLP client instance with optional configuration.

#### Methods

##### `initialize(): Promise<void>`

Initialize the OpenTelemetry SDK. Must be called before sending telemetry.

##### `trackCompletion(params: CompletionParams): Promise<void>`

Track an AI completion with full telemetry (trace, metrics, logs).

##### `trackTokens(params: TokenParams): Promise<void>`

Track token usage with metrics.

##### `trackCost(params: CostParams): Promise<void>`

Track cost with metrics.

##### `log(severity: 'debug' | 'info' | 'warn' | 'error', message: string, attributes?: Record<string, any>): void`

Send a log entry.

##### `trace<T>(name: string, fn: () => Promise<T>, attributes?: Record<string, any>): Promise<T>`

Create a custom trace span.

##### `shutdown(): Promise<void>`

Gracefully shutdown the OpenTelemetry SDK. Flushes pending telemetry.

##### `isInitialized(): boolean`

Check if the client is initialized.

##### `getConfig(): Readonly<Required<OTLPClientConfig>>`

Get the current configuration.

### Type Definitions

See `src/otlpClient.ts` for complete TypeScript interfaces:

- `OTLPClientConfig`: Client configuration
- `CompletionParams`: AI completion parameters
- `TokenParams`: Token usage parameters
- `CostParams`: Cost tracking parameters

## Examples

The `src/example.ts` file includes 8 comprehensive examples:

1. **Basic Completion Tracking**: Track a single AI completion
2. **Multiple Completions**: Track multiple completions with different models
3. **Token Tracking Only**: Track token usage without full completion
4. **Cost Tracking Only**: Track costs separately
5. **Custom Trace Spans**: Create nested custom spans
6. **Logging**: Log at different severity levels
7. **Error Handling**: Proper error handling and tracing
8. **Session Tracking**: Track multiple messages in a session

Run all examples:

```bash
npm run example
```

## Scripts

- `npm run build`: Compile TypeScript to JavaScript
- `npm run start`: Build and run the example
- `npm run example`: Build and run the example (alias)
- `npm run clean`: Remove build artifacts
- `npm run rebuild`: Clean and rebuild
- `npm run watch`: Watch mode for development

## Troubleshooting

### Connection Refused Error

```
Error: connect ECONNREFUSED 127.0.0.1:4317
```

**Solutions:**

1. Ensure the AI Development Insight Stack is running:
   ```bash
   docker-compose up -d
   ```

2. Verify OTLP collector is listening:
   ```bash
   docker-compose ps
   # Check otel-collector is "Up"
   ```

3. Check endpoint configuration:
   ```bash
   # Default is http://localhost:4317
   echo $OTLP_ENDPOINT
   ```

4. Test connection:
   ```bash
   curl -v http://localhost:4318/v1/traces
   # Should return 405 Method Not Allowed (expected)
   ```

### TypeScript Compilation Errors

```bash
# Clean build
npm run clean
npm install
npm run build
```

### Module Resolution Issues

Ensure `package.json` has `"type": "module"` for ES modules support.

### Debug Mode

Enable debug logging:

```bash
export DEBUG=true
npm run example
```

### Telemetry Not Appearing in Grafana

1. Check OTLP collector logs:
   ```bash
   docker-compose logs otel-collector
   ```

2. Verify data is being exported:
   - Prometheus: http://localhost:9090 (query: `ai_tokens_total`)
   - Tempo: Via Grafana Explore

3. Check Grafana data sources:
   - Configuration → Data Sources → Verify Prometheus, Tempo, Loki are connected

### Network/Firewall Issues

If using a remote OTLP collector:

```typescript
const client = new OTLPClient({
  endpoint: 'https://your-collector:4317',
  // ... other config
});
```

Ensure:
- Port 4317 (gRPC) or 4318 (HTTP) is accessible
- TLS certificates are properly configured (if using HTTPS)
- Firewall allows outbound connections

## Integration with AI Tools

### Claude Code

```typescript
// Hook into Claude Code completion events
const client = new OTLPClient({
  toolName: 'claude-code',
  toolProvider: 'anthropic',
  // ... other config
});

await client.initialize();

// Track each completion
claudeCode.on('completion', async (data) => {
  await client.trackCompletion({
    prompt: data.prompt,
    response: data.response,
    model: data.model,
    inputTokens: data.input_tokens,
    outputTokens: data.output_tokens,
    totalCost: calculateCost(data)
  });
});
```

### GitHub Copilot

```typescript
const client = new OTLPClient({
  toolName: 'github-copilot',
  toolProvider: 'github',
  // ... other config
});
```

### OpenAI Codex

```typescript
const client = new OTLPClient({
  toolName: 'openai-codex',
  toolProvider: 'openai',
  // ... other config
});
```

## Performance Considerations

- **Batching**: Telemetry is automatically batched (10s interval, max 1024 items)
- **Compression**: gRPC uses compression by default
- **Async Operations**: All tracking methods are async and non-blocking
- **Memory**: SDK includes memory limiter (512 MiB limit, 128 MiB spike)
- **Retries**: Automatic retry on failure (5s initial, 30s max, 5min timeout)

## Security

- **PII Protection**: User IDs are hashed by the collector
- **User Agent**: Automatically removed to prevent fingerprinting
- **TLS Support**: Use HTTPS endpoints for production deployments
- **Credentials**: Use environment variables, not hardcoded values

## Contributing

Contributions are welcome! Please ensure:

1. TypeScript strict mode compliance
2. Comprehensive JSDoc comments
3. Working examples in `src/example.ts`
4. Updated README with new features

## License

MIT License - See LICENSE file for details

## Support

- **Issues**: https://github.com/your-org/ai-development-insight-stack/issues
- **Documentation**: See repository README and OTEL collector config
- **Examples**: Run `npm run example` for working demonstrations

## Related Projects

- [OpenTelemetry JavaScript](https://github.com/open-telemetry/opentelemetry-js)
- [AI Development Insight Stack](https://github.com/your-org/ai-development-insight-stack)

---

**Version**: 1.0.0
**Last Updated**: 2025-11-07
