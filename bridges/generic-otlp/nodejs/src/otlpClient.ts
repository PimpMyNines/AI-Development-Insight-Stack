/**
 * AI Development Insight Stack - OTLP Client for Node.js/TypeScript
 *
 * Production-ready OpenTelemetry client for sending AI tool telemetry (traces, metrics, logs)
 * to the AI Development Insight Stack via OTLP gRPC protocol.
 *
 * @module otlpClient
 * @version 1.0.0
 */

import { trace, metrics, context, SpanStatusCode, Tracer, Attributes } from '@opentelemetry/api';
import { logs, SeverityNumber } from '@opentelemetry/api-logs';
import { NodeSDK } from '@opentelemetry/sdk-node';
import { Resource } from '@opentelemetry/resources';
import { OTLPTraceExporter } from '@opentelemetry/exporter-trace-otlp-grpc';
import { OTLPMetricExporter } from '@opentelemetry/exporter-metrics-otlp-grpc';
import { OTLPLogExporter } from '@opentelemetry/exporter-logs-otlp-grpc';
import { PeriodicExportingMetricReader } from '@opentelemetry/sdk-metrics';
import { BatchLogRecordProcessor } from '@opentelemetry/sdk-logs';
import {
  SEMRESATTRS_SERVICE_NAME,
  SEMRESATTRS_SERVICE_VERSION,
  SEMRESATTRS_DEPLOYMENT_ENVIRONMENT
} from '@opentelemetry/semantic-conventions';

// ============================================================================
// Type Definitions
// ============================================================================

/**
 * Configuration for the OTLP client
 */
export interface OTLPClientConfig {
  /** OTLP gRPC endpoint URL (default: http://localhost:4317) */
  endpoint?: string;

  /** Service name for OpenTelemetry (default: ai-dev-tool) */
  serviceName?: string;

  /** Service version (default: 1.0.0) */
  serviceVersion?: string;

  /** Deployment environment (development, staging, production) */
  environment?: string;

  /** AI tool name (e.g., claude-code, github-copilot, openai-codex) */
  toolName?: string;

  /** AI tool provider (e.g., anthropic, github, openai) */
  toolProvider?: string;

  /** AI tool version */
  toolVersion?: string;

  /** User identifier (will be hashed by collector for privacy) */
  userId?: string;

  /** User team or department */
  userTeam?: string;

  /** Project name */
  projectName?: string;

  /** Full repository path (e.g., github.com/org/repo) */
  projectRepository?: string;

  /** Enable debug logging */
  debug?: boolean;

  /** Custom resource attributes */
  customAttributes?: Record<string, string | number | boolean>;
}

/**
 * AI completion tracking parameters
 */
export interface CompletionParams {
  /** User prompt or input */
  prompt: string;

  /** AI-generated response */
  response: string;

  /** Model used (e.g., claude-3-opus, gpt-4) */
  model: string;

  /** Number of input tokens consumed */
  inputTokens: number;

  /** Number of output tokens generated */
  outputTokens: number;

  /** Total cost in USD */
  totalCost: number;

  /** Completion type (chat, code, embedding) */
  completionType?: string;

  /** Completion latency in milliseconds */
  latencyMs?: number;

  /** Unique request ID for tracing */
  requestId?: string;

  /** Session ID */
  sessionId?: string;

  /** Additional custom attributes */
  customAttributes?: Record<string, string | number | boolean>;
}

/**
 * Token usage tracking parameters
 */
export interface TokenParams {
  /** Number of input tokens */
  inputTokens: number;

  /** Number of output tokens */
  outputTokens: number;

  /** Model used */
  model: string;

  /** Operation type (completion, embedding, etc.) */
  operationType?: string;

  /** Additional custom attributes */
  customAttributes?: Record<string, string | number | boolean>;
}

/**
 * Cost tracking parameters
 */
export interface CostParams {
  /** Total cost in USD */
  totalCost: number;

  /** Model used */
  model: string;

  /** Operation type (completion, embedding, etc.) */
  operationType?: string;

  /** Number of input tokens (optional) */
  inputTokens?: number;

  /** Number of output tokens (optional) */
  outputTokens?: number;

  /** Additional custom attributes */
  customAttributes?: Record<string, string | number | boolean>;
}

// ============================================================================
// OTLP Client Class
// ============================================================================

/**
 * Production-ready OTLP client for sending AI tool telemetry
 *
 * Features:
 * - Full OpenTelemetry support (traces, metrics, logs)
 * - OTLP gRPC exporter with automatic batching
 * - Type-safe TypeScript interfaces
 * - Graceful error handling
 * - Configurable resource attributes
 *
 * @example
 * ```typescript
 * const client = new OTLPClient({
 *   endpoint: 'http://localhost:4317',
 *   serviceName: 'my-ai-app',
 *   toolName: 'claude-code',
 *   toolProvider: 'anthropic',
 *   userId: 'user@company.com',
 *   projectName: 'my-project'
 * });
 *
 * await client.initialize();
 *
 * await client.trackCompletion({
 *   prompt: 'Write a function...',
 *   response: 'def my_function()...',
 *   model: 'claude-3-opus',
 *   inputTokens: 100,
 *   outputTokens: 200,
 *   totalCost: 0.015
 * });
 *
 * await client.shutdown();
 * ```
 */
export class OTLPClient {
  private config: Required<OTLPClientConfig>;
  private sdk: NodeSDK | null = null;
  private tracer: Tracer | null = null;
  private initialized = false;

  /**
   * Creates a new OTLP client instance
   *
   * @param config - Client configuration
   */
  constructor(config: OTLPClientConfig = {}) {
    this.config = {
      endpoint: config.endpoint || process.env['OTLP_ENDPOINT'] || 'http://localhost:4317',
      serviceName: config.serviceName || process.env['SERVICE_NAME'] || 'ai-dev-tool',
      serviceVersion: config.serviceVersion || process.env['SERVICE_VERSION'] || '1.0.0',
      environment: config.environment || process.env['ENVIRONMENT'] || 'development',
      toolName: config.toolName || process.env['AI_TOOL_NAME'] || 'claude-code',
      toolProvider: config.toolProvider || process.env['AI_TOOL_PROVIDER'] || 'anthropic',
      toolVersion: config.toolVersion || process.env['AI_TOOL_VERSION'] || '1.0.0',
      userId: config.userId || process.env['USER_ID'] || 'anonymous',
      userTeam: config.userTeam || process.env['USER_TEAM'] || 'unknown',
      projectName: config.projectName || process.env['PROJECT_NAME'] || 'unknown-project',
      projectRepository: config.projectRepository || process.env['PROJECT_REPOSITORY'] || '',
      debug: config.debug || process.env['DEBUG'] === 'true',
      customAttributes: config.customAttributes || {}
    };
  }

  /**
   * Initialize the OpenTelemetry SDK
   *
   * Must be called before sending any telemetry.
   * Sets up OTLP exporters for traces, metrics, and logs.
   *
   * @throws {Error} If initialization fails
   */
  async initialize(): Promise<void> {
    if (this.initialized) {
      if (this.config.debug) {
        console.log('[OTLPClient] Already initialized, skipping...');
      }
      return;
    }

    try {
      // Create resource with all attributes following the collector schema
      const resource = new Resource({
        [SEMRESATTRS_SERVICE_NAME]: this.config.serviceName,
        [SEMRESATTRS_SERVICE_VERSION]: this.config.serviceVersion,
        [SEMRESATTRS_DEPLOYMENT_ENVIRONMENT]: this.config.environment,

        // AI Tool attributes
        'ai.tool.name': this.config.toolName,
        'ai.tool.provider': this.config.toolProvider,
        'ai.tool.version': this.config.toolVersion,

        // User attributes
        'user.id': this.config.userId,
        'user.team': this.config.userTeam,

        // Project attributes
        'project.name': this.config.projectName,
        'project.repository': this.config.projectRepository,

        // Custom attributes
        ...this.config.customAttributes
      });

      // Configure OTLP exporters
      const traceExporter = new OTLPTraceExporter({
        url: this.config.endpoint,
      });

      const metricExporter = new OTLPMetricExporter({
        url: this.config.endpoint,
      });

      const logExporter = new OTLPLogExporter({
        url: this.config.endpoint,
      });

      // Initialize Node SDK with all exporters
      this.sdk = new NodeSDK({
        resource,
        traceExporter,
        metricReader: new PeriodicExportingMetricReader({
          exporter: metricExporter,
          exportIntervalMillis: 10000, // Export every 10 seconds
        }) as any, // Type workaround for OpenTelemetry SDK compatibility
        logRecordProcessor: new BatchLogRecordProcessor(logExporter),
      });

      await this.sdk.start();

      // Get tracer for trace operations
      this.tracer = trace.getTracer(this.config.serviceName, this.config.serviceVersion);

      this.initialized = true;

      if (this.config.debug) {
        console.log('[OTLPClient] Initialized successfully');
        console.log(`[OTLPClient] Endpoint: ${this.config.endpoint}`);
        console.log(`[OTLPClient] Service: ${this.config.serviceName}`);
        console.log(`[OTLPClient] Tool: ${this.config.toolName} (${this.config.toolProvider})`);
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      console.error(`[OTLPClient] Initialization failed: ${errorMessage}`);
      throw new Error(`Failed to initialize OTLP client: ${errorMessage}`);
    }
  }

  /**
   * Track an AI completion with full telemetry (trace, metrics, logs)
   *
   * Sends:
   * - Trace span with completion details
   * - Metrics for tokens and cost
   * - Log entry with completion summary
   *
   * @param params - Completion parameters
   * @returns Promise that resolves when telemetry is sent
   *
   * @example
   * ```typescript
   * await client.trackCompletion({
   *   prompt: 'Write a function to sort an array',
   *   response: 'function sortArray(arr) { return arr.sort(); }',
   *   model: 'claude-3-opus',
   *   inputTokens: 50,
   *   outputTokens: 100,
   *   totalCost: 0.0075,
   *   completionType: 'code',
   *   latencyMs: 1500
   * });
   * ```
   */
  async trackCompletion(params: CompletionParams): Promise<void> {
    this.ensureInitialized();

    const {
      prompt,
      response,
      model,
      inputTokens,
      outputTokens,
      totalCost,
      completionType = 'completion',
      latencyMs,
      requestId,
      sessionId,
      customAttributes = {}
    } = params;

    try {
      // Create trace span
      const span = this.tracer!.startSpan('ai.completion', {
        attributes: {
          'ai.cost.model': model,
          'ai.cost.input_tokens': inputTokens,
          'ai.cost.output_tokens': outputTokens,
          'ai.cost.total_tokens': inputTokens + outputTokens,
          'ai.cost.total_cost': totalCost,
          'ai.completion.type': completionType,
          'ai.prompt.length': prompt.length,
          'ai.response.length': response.length,
          ...(latencyMs && { 'ai.completion.latency_ms': latencyMs }),
          ...(requestId && { 'ai.request.id': requestId }),
          ...(sessionId && { 'session.id': sessionId }),
          ...customAttributes
        }
      });

      // Add events to span
      span.addEvent('prompt_sent', {
        'prompt.preview': prompt.substring(0, 200)
      });

      span.addEvent('response_received', {
        'response.preview': response.substring(0, 200)
      });

      span.setStatus({ code: SpanStatusCode.OK });
      span.end();

      // Record metrics
      await this.trackTokens({
        inputTokens,
        outputTokens,
        model,
        operationType: completionType,
        customAttributes
      });

      await this.trackCost({
        totalCost,
        model,
        operationType: completionType,
        inputTokens,
        outputTokens,
        customAttributes
      });

      // Send log entry
      this.log('info', `AI completion: ${model} - ${inputTokens}+${outputTokens} tokens, $${totalCost.toFixed(4)}`, {
        'ai.cost.model': model,
        'ai.cost.input_tokens': inputTokens,
        'ai.cost.output_tokens': outputTokens,
        'ai.cost.total_cost': totalCost,
        'ai.completion.type': completionType,
        ...customAttributes
      });

      if (this.config.debug) {
        console.log(`[OTLPClient] Tracked completion: ${model}, ${inputTokens}+${outputTokens} tokens, $${totalCost.toFixed(4)}`);
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      console.error(`[OTLPClient] Failed to track completion: ${errorMessage}`);
    }
  }

  /**
   * Track token usage with metrics
   *
   * @param params - Token parameters
   * @returns Promise that resolves when metric is recorded
   *
   * @example
   * ```typescript
   * await client.trackTokens({
   *   inputTokens: 100,
   *   outputTokens: 200,
   *   model: 'claude-3-opus',
   *   operationType: 'code'
   * });
   * ```
   */
  async trackTokens(params: TokenParams): Promise<void> {
    this.ensureInitialized();

    const {
      inputTokens,
      outputTokens,
      model,
      operationType = 'completion',
      customAttributes = {}
    } = params;

    try {
      const meter = metrics.getMeter(this.config.serviceName, this.config.serviceVersion);

      // Record input tokens
      const inputTokenCounter = meter.createCounter('ai.tokens.input', {
        description: 'Number of input tokens consumed',
        unit: 'tokens'
      });
      inputTokenCounter.add(inputTokens, {
        'ai.cost.model': model,
        'ai.operation.type': operationType,
        ...customAttributes
      });

      // Record output tokens
      const outputTokenCounter = meter.createCounter('ai.tokens.output', {
        description: 'Number of output tokens generated',
        unit: 'tokens'
      });
      outputTokenCounter.add(outputTokens, {
        'ai.cost.model': model,
        'ai.operation.type': operationType,
        ...customAttributes
      });

      // Record total tokens
      const totalTokenCounter = meter.createCounter('ai.tokens.total', {
        description: 'Total number of tokens (input + output)',
        unit: 'tokens'
      });
      totalTokenCounter.add(inputTokens + outputTokens, {
        'ai.cost.model': model,
        'ai.operation.type': operationType,
        ...customAttributes
      });

      if (this.config.debug) {
        console.log(`[OTLPClient] Tracked tokens: ${inputTokens}+${outputTokens} (${model})`);
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      console.error(`[OTLPClient] Failed to track tokens: ${errorMessage}`);
    }
  }

  /**
   * Track cost with metrics
   *
   * @param params - Cost parameters
   * @returns Promise that resolves when metric is recorded
   *
   * @example
   * ```typescript
   * await client.trackCost({
   *   totalCost: 0.015,
   *   model: 'claude-3-opus',
   *   operationType: 'code',
   *   inputTokens: 100,
   *   outputTokens: 200
   * });
   * ```
   */
  async trackCost(params: CostParams): Promise<void> {
    this.ensureInitialized();

    const {
      totalCost,
      model,
      operationType = 'completion',
      inputTokens,
      outputTokens,
      customAttributes = {}
    } = params;

    try {
      const meter = metrics.getMeter(this.config.serviceName, this.config.serviceVersion);

      // Record cost
      const costCounter = meter.createCounter('ai.cost.total', {
        description: 'Total cost in USD',
        unit: 'USD'
      });

      const attributes: Attributes = {
        'ai.cost.model': model,
        'ai.operation.type': operationType,
        ...customAttributes
      };

      if (inputTokens !== undefined) {
        attributes['ai.cost.input_tokens'] = inputTokens;
      }
      if (outputTokens !== undefined) {
        attributes['ai.cost.output_tokens'] = outputTokens;
      }

      costCounter.add(totalCost, attributes);

      if (this.config.debug) {
        console.log(`[OTLPClient] Tracked cost: $${totalCost.toFixed(4)} (${model})`);
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      console.error(`[OTLPClient] Failed to track cost: ${errorMessage}`);
    }
  }

  /**
   * Send a log entry
   *
   * @param severity - Log severity (debug, info, warn, error)
   * @param message - Log message
   * @param attributes - Additional log attributes
   *
   * @example
   * ```typescript
   * client.log('info', 'AI completion successful', {
   *   'ai.cost.model': 'claude-3-opus',
   *   'request.id': '12345'
   * });
   * ```
   */
  log(
    severity: 'debug' | 'info' | 'warn' | 'error',
    message: string,
    attributes: Record<string, string | number | boolean> = {}
  ): void {
    this.ensureInitialized();

    try {
      const logger = logs.getLogger(this.config.serviceName, this.config.serviceVersion);

      const severityMap = {
        debug: SeverityNumber.DEBUG,
        info: SeverityNumber.INFO,
        warn: SeverityNumber.WARN,
        error: SeverityNumber.ERROR
      };

      logger.emit({
        severityNumber: severityMap[severity],
        severityText: severity.toUpperCase(),
        body: message,
        attributes
      });

      if (this.config.debug) {
        console.log(`[OTLPClient] Log [${severity.toUpperCase()}]: ${message}`);
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      console.error(`[OTLPClient] Failed to send log: ${errorMessage}`);
    }
  }

  /**
   * Create a custom trace span
   *
   * @param name - Span name
   * @param fn - Function to execute within the span
   * @param attributes - Span attributes
   * @returns Promise resolving to the function result
   *
   * @example
   * ```typescript
   * const result = await client.trace('process_data', async () => {
   *   // Your code here
   *   return processedData;
   * }, {
   *   'data.size': dataSize,
   *   'operation.type': 'processing'
   * });
   * ```
   */
  async trace<T>(
    name: string,
    fn: () => Promise<T>,
    attributes: Record<string, string | number | boolean> = {}
  ): Promise<T> {
    this.ensureInitialized();

    const span = this.tracer!.startSpan(name, { attributes });

    try {
      const result = await context.with(trace.setSpan(context.active(), span), fn);
      span.setStatus({ code: SpanStatusCode.OK });
      return result;
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      span.setStatus({
        code: SpanStatusCode.ERROR,
        message: errorMessage
      });
      span.recordException(error as Error);
      throw error;
    } finally {
      span.end();
    }
  }

  /**
   * Gracefully shutdown the OpenTelemetry SDK
   *
   * Flushes all pending telemetry and closes exporters.
   * Should be called before application exit.
   *
   * @returns Promise that resolves when shutdown is complete
   *
   * @example
   * ```typescript
   * // Graceful shutdown on exit
   * process.on('SIGTERM', async () => {
   *   await client.shutdown();
   *   process.exit(0);
   * });
   * ```
   */
  async shutdown(): Promise<void> {
    if (!this.initialized || !this.sdk) {
      return;
    }

    try {
      if (this.config.debug) {
        console.log('[OTLPClient] Shutting down...');
      }

      await this.sdk.shutdown();
      this.initialized = false;

      if (this.config.debug) {
        console.log('[OTLPClient] Shutdown complete');
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      console.error(`[OTLPClient] Shutdown failed: ${errorMessage}`);
    }
  }

  /**
   * Check if the client is initialized
   *
   * @returns True if initialized, false otherwise
   */
  isInitialized(): boolean {
    return this.initialized;
  }

  /**
   * Get the current configuration
   *
   * @returns Client configuration
   */
  getConfig(): Readonly<Required<OTLPClientConfig>> {
    return { ...this.config };
  }

  /**
   * Ensure the client is initialized, throw error if not
   * @private
   */
  private ensureInitialized(): void {
    if (!this.initialized) {
      throw new Error('OTLPClient not initialized. Call initialize() first.');
    }
  }
}

// ============================================================================
// Exports
// ============================================================================

export default OTLPClient;
