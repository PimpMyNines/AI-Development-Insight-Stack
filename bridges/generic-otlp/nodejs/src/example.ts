/**
 * AI Development Insight Stack - OTLP Client Example
 *
 * Demonstrates how to use the OTLP client to send AI tool telemetry
 * to the AI Development Insight Stack.
 *
 * Run with:
 *   npm run example
 *
 * Or build first and run directly:
 *   npm run build
 *   node dist/example.js
 *
 * @module example
 */

import { OTLPClient } from './otlpClient.js';

/**
 * Sleep helper for simulating delays
 */
const sleep = (ms: number): Promise<void> => new Promise(resolve => setTimeout(resolve, ms));

/**
 * Example 1: Basic completion tracking
 */
async function example1BasicCompletion(client: OTLPClient): Promise<void> {
  console.log('\n=== Example 1: Basic Completion Tracking ===\n');

  await client.trackCompletion({
    prompt: 'Write a TypeScript function to calculate fibonacci numbers',
    response: 'function fibonacci(n: number): number {\n  if (n <= 1) return n;\n  return fibonacci(n - 1) + fibonacci(n - 2);\n}',
    model: 'claude-3-opus',
    inputTokens: 150,
    outputTokens: 80,
    totalCost: 0.0115,
    completionType: 'code',
    latencyMs: 1200,
    requestId: 'req-001',
    sessionId: 'session-abc123'
  });

  console.log('✓ Tracked basic completion with trace, metrics, and logs');
}

/**
 * Example 2: Multiple completions with different models
 */
async function example2MultipleCompletions(client: OTLPClient): Promise<void> {
  console.log('\n=== Example 2: Multiple Completions (Different Models) ===\n');

  const completions = [
    {
      prompt: 'Explain async/await in JavaScript',
      response: 'Async/await is syntactic sugar for promises...',
      model: 'claude-3-sonnet',
      inputTokens: 50,
      outputTokens: 200,
      totalCost: 0.0075,
      completionType: 'chat'
    },
    {
      prompt: 'Generate a REST API endpoint for user authentication',
      response: 'app.post("/api/auth/login", async (req, res) => {...',
      model: 'claude-3-opus',
      inputTokens: 100,
      outputTokens: 300,
      totalCost: 0.02,
      completionType: 'code'
    },
    {
      prompt: 'What are the best practices for error handling?',
      response: 'Best practices for error handling include...',
      model: 'claude-3-haiku',
      inputTokens: 60,
      outputTokens: 150,
      totalCost: 0.0021,
      completionType: 'chat'
    }
  ];

  for (const completion of completions) {
    await client.trackCompletion({
      ...completion,
      latencyMs: Math.floor(Math.random() * 2000) + 500
    });

    console.log(`✓ Tracked ${completion.model} completion (${completion.completionType})`);
    await sleep(500); // Small delay between requests
  }

  console.log('\n✓ Tracked multiple completions across different models');
}

/**
 * Example 3: Token tracking only (without full completion)
 */
async function example3TokenTracking(client: OTLPClient): Promise<void> {
  console.log('\n=== Example 3: Token Tracking Only ===\n');

  await client.trackTokens({
    inputTokens: 500,
    outputTokens: 1000,
    model: 'claude-3-opus',
    operationType: 'embedding',
    customAttributes: {
      'embedding.dimension': 1536,
      'batch.size': 10
    }
  });

  console.log('✓ Tracked token usage for embedding operation');
}

/**
 * Example 4: Cost tracking only
 */
async function example4CostTracking(client: OTLPClient): Promise<void> {
  console.log('\n=== Example 4: Cost Tracking Only ===\n');

  await client.trackCost({
    totalCost: 0.125,
    model: 'claude-3-opus',
    operationType: 'batch_processing',
    inputTokens: 5000,
    outputTokens: 2500,
    customAttributes: {
      'batch.id': 'batch-789',
      'batch.items': 50
    }
  });

  console.log('✓ Tracked cost for batch processing operation');
}

/**
 * Example 5: Custom trace spans
 */
async function example5CustomTraces(client: OTLPClient): Promise<void> {
  console.log('\n=== Example 5: Custom Trace Spans ===\n');

  await client.trace('data_preprocessing', async () => {
    console.log('  - Processing data...');
    await sleep(300);

    await client.trace('load_data', async () => {
      console.log('    - Loading data from source...');
      await sleep(200);
    }, {
      'data.source': 'database',
      'data.size': 1024
    });

    await client.trace('transform_data', async () => {
      console.log('    - Transforming data...');
      await sleep(150);
    }, {
      'transform.type': 'normalization'
    });
  }, {
    'operation.type': 'preprocessing',
    'pipeline.stage': 1
  });

  console.log('✓ Created nested custom trace spans');
}

/**
 * Example 6: Logging at different severity levels
 */
async function example6Logging(client: OTLPClient): Promise<void> {
  console.log('\n=== Example 6: Logging (Different Severity Levels) ===\n');

  client.log('debug', 'Debug message: Starting AI completion request', {
    'debug.level': 'verbose',
    'request.id': 'req-debug-001'
  });

  client.log('info', 'AI completion successful', {
    'ai.cost.model': 'claude-3-opus',
    'completion.duration_ms': 1500
  });

  client.log('warn', 'Rate limit approaching threshold', {
    'rate_limit.current': 90,
    'rate_limit.max': 100,
    'rate_limit.unit': 'requests_per_minute'
  });

  client.log('error', 'AI completion failed', {
    'error.type': 'timeout',
    'error.message': 'Request timed out after 30s',
    'retry.count': 3
  });

  console.log('✓ Sent logs at all severity levels');
}

/**
 * Example 7: Simulated error handling
 */
async function example7ErrorHandling(client: OTLPClient): Promise<void> {
  console.log('\n=== Example 7: Error Handling ===\n');

  try {
    await client.trace('risky_operation', async () => {
      console.log('  - Attempting risky operation...');
      await sleep(200);
      throw new Error('Simulated failure for demonstration');
    }, {
      'operation.type': 'risky',
      'retry.enabled': true
    });
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Unknown error';
    console.log(`✓ Caught and traced error: ${errorMessage}`);

    // Log the error
    client.log('error', 'Operation failed', {
      'error.message': errorMessage,
      'error.type': 'operation_failure'
    });
  }
}

/**
 * Example 8: Session tracking
 */
async function example8SessionTracking(client: OTLPClient): Promise<void> {
  console.log('\n=== Example 8: Session Tracking ===\n');

  const sessionId = `session-${Date.now()}`;
  console.log(`Session ID: ${sessionId}\n`);

  // Track multiple completions in the same session
  for (let i = 1; i <= 3; i++) {
    await client.trackCompletion({
      prompt: `Prompt ${i} in session`,
      response: `Response ${i} from AI`,
      model: 'claude-3-sonnet',
      inputTokens: 50 + i * 10,
      outputTokens: 100 + i * 20,
      totalCost: 0.005 + i * 0.002,
      completionType: 'chat',
      sessionId,
      requestId: `${sessionId}-req-${i}`,
      customAttributes: {
        'message.number': i,
        'session.total_messages': 3
      }
    });

    console.log(`  ✓ Tracked message ${i}/3 in session`);
    await sleep(300);
  }

  console.log('\n✓ Tracked complete session with multiple messages');
}

/**
 * Main example function
 */
async function main(): Promise<void> {
  console.log('╔════════════════════════════════════════════════════════════════╗');
  console.log('║   AI Development Insight Stack - OTLP Client Example         ║');
  console.log('╚════════════════════════════════════════════════════════════════╝');

  // Configuration from environment variables or defaults
  const config = {
    endpoint: process.env['OTLP_ENDPOINT'] || 'http://localhost:4317',
    serviceName: process.env['SERVICE_NAME'] || 'otlp-nodejs-example',
    toolName: process.env['AI_TOOL_NAME'] || 'claude-code',
    toolProvider: process.env['AI_TOOL_PROVIDER'] || 'anthropic',
    toolVersion: process.env['AI_TOOL_VERSION'] || '1.5.0',
    userId: process.env['USER_ID'] || 'demo-user@example.com',
    userTeam: process.env['USER_TEAM'] || 'engineering',
    projectName: process.env['PROJECT_NAME'] || 'ai-insight-demo',
    projectRepository: process.env['PROJECT_REPOSITORY'] || 'github.com/example/ai-insight-demo',
    environment: process.env['ENVIRONMENT'] || 'development',
    debug: process.env['DEBUG'] === 'true'
  };

  console.log('\nConfiguration:');
  console.log(`  Endpoint:    ${config.endpoint}`);
  console.log(`  Service:     ${config.serviceName}`);
  console.log(`  Tool:        ${config.toolName} (${config.toolProvider})`);
  console.log(`  User:        ${config.userId}`);
  console.log(`  Project:     ${config.projectName}`);
  console.log(`  Environment: ${config.environment}`);

  // Create and initialize client
  const client = new OTLPClient(config);

  try {
    console.log('\n🚀 Initializing OTLP client...');
    await client.initialize();
    console.log('✓ Client initialized successfully\n');

    // Run all examples
    await example1BasicCompletion(client);
    await sleep(1000);

    await example2MultipleCompletions(client);
    await sleep(1000);

    await example3TokenTracking(client);
    await sleep(1000);

    await example4CostTracking(client);
    await sleep(1000);

    await example5CustomTraces(client);
    await sleep(1000);

    await example6Logging(client);
    await sleep(1000);

    await example7ErrorHandling(client);
    await sleep(1000);

    await example8SessionTracking(client);
    await sleep(1000);

    console.log('\n✅ All examples completed successfully!');
    console.log('\nTelemetry has been sent to: ' + config.endpoint);
    console.log('\nYou can now view the data in:');
    console.log('  - Grafana:    http://localhost:3000');
    console.log('  - Prometheus: http://localhost:9090');
    console.log('  - Tempo:      http://localhost:3000 (via Grafana)');
    console.log('  - Loki:       http://localhost:3000 (via Grafana)');

  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Unknown error';
    console.error('\n❌ Error running examples:', errorMessage);

    if (errorMessage.includes('ECONNREFUSED') || errorMessage.includes('connect')) {
      console.error('\n⚠️  Connection Error:');
      console.error('   The OTLP collector is not reachable at', config.endpoint);
      console.error('   Please ensure:');
      console.error('   1. The AI Development Insight Stack is running: docker-compose up -d');
      console.error('   2. The OTLP endpoint is correct (default: http://localhost:4317)');
      console.error('   3. No firewall is blocking the connection');
    }

    process.exit(1);
  } finally {
    // Graceful shutdown
    console.log('\n🛑 Shutting down client...');
    await client.shutdown();
    console.log('✓ Client shutdown complete');
  }
}

// Handle graceful shutdown
process.on('SIGINT', async () => {
  console.log('\n\n⚠️  Received SIGINT, shutting down gracefully...');
  process.exit(0);
});

process.on('SIGTERM', async () => {
  console.log('\n\n⚠️  Received SIGTERM, shutting down gracefully...');
  process.exit(0);
});

// Run the example
main().catch((error) => {
  const errorMessage = error instanceof Error ? error.message : 'Unknown error';
  console.error('Fatal error:', errorMessage);
  process.exit(1);
});
