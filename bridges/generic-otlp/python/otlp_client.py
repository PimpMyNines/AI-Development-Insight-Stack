"""
AI Development Insight Stack - Python OTLP Client
Production-ready OpenTelemetry client for sending AI tool telemetry via OTLP.

This module provides a thread-safe client for tracking AI tool usage including
completions, token consumption, and cost metrics. Supports traces, metrics, and logs.

Usage:
    from otlp_client import OTLPClient

    client = OTLPClient(
        endpoint="http://localhost:4317",
        service_name="my-ai-tool",
        tool_name="claude-code",
        tool_provider="anthropic"
    )

    client.track_completion(
        prompt="Write a function",
        response="def hello(): ...",
        model="claude-3-opus",
        tokens_in=100,
        tokens_out=50,
        cost=0.015
    )
"""

import logging
import os
import time
from typing import Dict, Optional, Any
from contextlib import contextmanager
import threading

from opentelemetry import trace, metrics as otel_metrics
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.trace import Status, StatusCode
from opentelemetry.metrics import CallbackOptions, Observation

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OTLPClient:
    """
    Thread-safe OTLP client for AI tool telemetry.

    Manages OpenTelemetry traces, metrics, and logs for AI development tools.
    Automatically handles resource attributes, batching, and error recovery.

    Attributes:
        endpoint: OTLP gRPC endpoint URL (e.g., "http://localhost:4317")
        service_name: Service identifier (e.g., "my-ai-tool")
        tool_name: AI tool name (e.g., "claude-code", "github-copilot")
        tool_provider: Tool provider (e.g., "anthropic", "github", "openai")
        resource_attributes: Additional resource attributes
    """

    def __init__(
        self,
        endpoint: str = "http://localhost:4317",
        service_name: str = "ai-dev-tool",
        tool_name: str = "generic-ai-tool",
        tool_provider: Optional[str] = None,
        tool_version: Optional[str] = None,
        user_id: Optional[str] = None,
        user_team: Optional[str] = None,
        project_name: Optional[str] = None,
        project_repository: Optional[str] = None,
        environment: str = "development",
        resource_attributes: Optional[Dict[str, Any]] = None,
        insecure: bool = True,
        timeout: int = 10,
    ):
        """
        Initialize the OTLP client with OpenTelemetry SDK.

        Args:
            endpoint: OTLP gRPC endpoint URL
            service_name: Service identifier for telemetry
            tool_name: AI tool name (lowercase recommended)
            tool_provider: Tool provider (derived from tool_name if not set)
            tool_version: Tool version string
            user_id: User identifier (will be hashed by collector)
            user_team: User's team or department
            project_name: Project/repository name
            project_repository: Full repository path (e.g., "github.com/org/repo")
            environment: Deployment environment (development/staging/production)
            resource_attributes: Additional custom resource attributes
            insecure: Use insecure connection (TLS disabled)
            timeout: Export timeout in seconds
        """
        self.endpoint = endpoint
        self.service_name = service_name
        self.tool_name = tool_name
        self.tool_provider = tool_provider or self._derive_provider(tool_name)
        self.tool_version = tool_version
        self.insecure = insecure
        self.timeout = timeout
        self._lock = threading.Lock()

        # Build resource attributes following the schema
        attributes = {
            SERVICE_NAME: service_name,
            "ai.tool.name": tool_name,
        }

        # Add optional attributes if provided
        if self.tool_provider:
            attributes["ai.tool.provider"] = self.tool_provider
        if tool_version:
            attributes["ai.tool.version"] = tool_version
        if user_id:
            attributes["user.id"] = user_id
        if user_team:
            attributes["user.team"] = user_team
        if project_name:
            attributes["project.name"] = project_name
        if project_repository:
            attributes["project.repository"] = project_repository
        attributes["deployment.environment"] = environment

        # Merge custom attributes
        if resource_attributes:
            attributes.update(resource_attributes)

        # Create resource
        self.resource = Resource.create(attributes)

        # Initialize telemetry components
        self._init_tracing()
        self._init_metrics()

        # Metric storage for cost tracking
        self._total_cost = 0.0
        self._total_input_tokens = 0
        self._total_output_tokens = 0
        self._completion_count = 0

        logger.info(
            f"OTLP Client initialized: endpoint={endpoint}, "
            f"service={service_name}, tool={tool_name}, provider={self.tool_provider}"
        )

    def _derive_provider(self, tool_name: str) -> str:
        """Derive provider from tool name for common tools."""
        tool_lower = tool_name.lower()
        if "claude" in tool_lower:
            return "anthropic"
        elif "copilot" in tool_lower or "github" in tool_lower:
            return "github"
        elif "openai" in tool_lower or "gpt" in tool_lower or "chatgpt" in tool_lower:
            return "openai"
        return "unknown"

    def _init_tracing(self) -> None:
        """Initialize OpenTelemetry tracing with OTLP exporter."""
        try:
            # Create OTLP trace exporter
            trace_exporter = OTLPSpanExporter(
                endpoint=self.endpoint,
                insecure=self.insecure,
                timeout=self.timeout,
            )

            # Create tracer provider with resource
            tracer_provider = TracerProvider(resource=self.resource)

            # Add batch span processor
            span_processor = BatchSpanProcessor(trace_exporter)
            tracer_provider.add_span_processor(span_processor)

            # Set as global tracer provider
            trace.set_tracer_provider(tracer_provider)

            # Get tracer instance
            self.tracer = trace.get_tracer(__name__)

            logger.info("Tracing initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize tracing: {e}")
            # Create a no-op tracer as fallback
            self.tracer = trace.get_tracer(__name__)

    def _init_metrics(self) -> None:
        """Initialize OpenTelemetry metrics with OTLP exporter."""
        try:
            # Create OTLP metric exporter
            metric_exporter = OTLPMetricExporter(
                endpoint=self.endpoint,
                insecure=self.insecure,
                timeout=self.timeout,
            )

            # Create metric reader with periodic export (every 30 seconds)
            metric_reader = PeriodicExportingMetricReader(
                metric_exporter,
                export_interval_millis=30000,  # 30 seconds
            )

            # Create meter provider with resource
            meter_provider = MeterProvider(
                resource=self.resource,
                metric_readers=[metric_reader],
            )

            # Set as global meter provider
            otel_metrics.set_meter_provider(meter_provider)

            # Get meter instance
            self.meter = otel_metrics.get_meter(__name__)

            # Create metrics
            self._create_metrics()

            logger.info("Metrics initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize metrics: {e}")
            # Create a no-op meter as fallback
            self.meter = otel_metrics.get_meter(__name__)
            self._create_metrics()

    def _create_metrics(self) -> None:
        """Create metric instruments for AI tool telemetry."""
        # Counter: Total completions
        self.completion_counter = self.meter.create_counter(
            name="ai.completions.count",
            description="Total number of AI completions",
            unit="1",
        )

        # Counter: Token usage
        self.token_counter = self.meter.create_counter(
            name="ai.tokens.count",
            description="Total tokens consumed (input + output)",
            unit="tokens",
        )

        # Counter: Cost tracking
        self.cost_counter = self.meter.create_counter(
            name="ai.cost.total",
            description="Total cost in USD",
            unit="USD",
        )

        # Histogram: Completion latency
        self.latency_histogram = self.meter.create_histogram(
            name="ai.completion.latency",
            description="AI completion latency distribution",
            unit="ms",
        )

        # Histogram: Token count distribution
        self.token_histogram = self.meter.create_histogram(
            name="ai.tokens.distribution",
            description="Token count distribution per completion",
            unit="tokens",
        )

        # Observable Gauge: Current session metrics
        self.meter.create_observable_gauge(
            name="ai.session.total_cost",
            callbacks=[self._observe_total_cost],
            description="Total cost for current session",
            unit="USD",
        )

        self.meter.create_observable_gauge(
            name="ai.session.completions",
            callbacks=[self._observe_completion_count],
            description="Total completions in current session",
            unit="1",
        )

    def _observe_total_cost(self, options: CallbackOptions) -> list[Observation]:
        """Callback for observable gauge: total cost."""
        return [Observation(value=self._total_cost)]

    def _observe_completion_count(self, options: CallbackOptions) -> list[Observation]:
        """Callback for observable gauge: completion count."""
        return [Observation(value=self._completion_count)]

    @contextmanager
    def trace_operation(
        self,
        operation_name: str,
        attributes: Optional[Dict[str, Any]] = None
    ):
        """
        Context manager for tracing operations.

        Usage:
            with client.trace_operation("ai.completion", {"model": "gpt-4"}):
                # Your code here
                pass

        Args:
            operation_name: Name of the operation/span
            attributes: Additional span attributes
        """
        with self.tracer.start_as_current_span(operation_name) as span:
            if attributes:
                for key, value in attributes.items():
                    span.set_attribute(key, value)
            try:
                yield span
            except Exception as e:
                span.set_status(Status(StatusCode.ERROR, str(e)))
                span.record_exception(e)
                raise

    def track_completion(
        self,
        prompt: str,
        response: str,
        model: str,
        tokens_in: int,
        tokens_out: int,
        cost: float,
        latency_ms: Optional[float] = None,
        completion_type: str = "code",
        request_id: Optional[str] = None,
        session_id: Optional[str] = None,
        additional_attributes: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Track an AI completion with full telemetry.

        Creates a trace span and records metrics for a single AI completion.
        Includes prompt, response, token usage, cost, and latency.

        Args:
            prompt: Input prompt text
            response: Generated response text
            model: Model identifier (e.g., "claude-3-opus", "gpt-4")
            tokens_in: Number of input tokens
            tokens_out: Number of output tokens
            cost: Total cost in USD
            latency_ms: Completion latency in milliseconds
            completion_type: Type of completion (code/chat/embedding)
            request_id: Unique request identifier
            session_id: Session identifier
            additional_attributes: Additional custom attributes
        """
        with self._lock:
            try:
                # Build attributes
                attributes = {
                    "ai.cost.model": model,
                    "ai.cost.input_tokens": tokens_in,
                    "ai.cost.output_tokens": tokens_out,
                    "ai.cost.total_cost": cost,
                    "ai.completion.type": completion_type,
                    "ai.prompt.length": len(prompt),
                    "ai.response.length": len(response),
                }

                if latency_ms is not None:
                    attributes["ai.completion.latency_ms"] = latency_ms
                if request_id:
                    attributes["ai.request.id"] = request_id
                if session_id:
                    attributes["session.id"] = session_id
                if additional_attributes:
                    attributes.update(additional_attributes)

                # Create trace span
                with self.trace_operation("ai.completion", attributes) as span:
                    # Add prompt and response as span events
                    span.add_event(
                        "prompt",
                        attributes={"content": prompt[:1000]}  # Truncate to 1000 chars
                    )
                    span.add_event(
                        "response",
                        attributes={"content": response[:1000]}  # Truncate to 1000 chars
                    )

                    # Update session metrics
                    self._total_cost += cost
                    self._total_input_tokens += tokens_in
                    self._total_output_tokens += tokens_out
                    self._completion_count += 1

                    # Record metrics
                    metric_attrs = {
                        "model": model,
                        "completion_type": completion_type,
                    }

                    self.completion_counter.add(1, attributes=metric_attrs)
                    self.token_counter.add(
                        tokens_in + tokens_out,
                        attributes={**metric_attrs, "token_type": "total"}
                    )
                    self.token_counter.add(
                        tokens_in,
                        attributes={**metric_attrs, "token_type": "input"}
                    )
                    self.token_counter.add(
                        tokens_out,
                        attributes={**metric_attrs, "token_type": "output"}
                    )
                    self.cost_counter.add(cost, attributes=metric_attrs)

                    if latency_ms is not None:
                        self.latency_histogram.record(latency_ms, attributes=metric_attrs)

                    self.token_histogram.record(
                        tokens_in + tokens_out,
                        attributes=metric_attrs
                    )

                logger.debug(
                    f"Tracked completion: model={model}, tokens={tokens_in}+{tokens_out}, "
                    f"cost=${cost:.4f}"
                )
            except Exception as e:
                logger.error(f"Failed to track completion: {e}")

    def track_tokens(
        self,
        input_tokens: int,
        output_tokens: int,
        model: str,
        operation_type: str = "unknown",
    ) -> None:
        """
        Track token usage without full completion details.

        Useful for lightweight token tracking when prompt/response aren't available.

        Args:
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            model: Model identifier
            operation_type: Type of operation (code/chat/embedding)
        """
        try:
            attributes = {
                "model": model,
                "operation_type": operation_type,
            }

            total_tokens = input_tokens + output_tokens

            self.token_counter.add(
                total_tokens,
                attributes={**attributes, "token_type": "total"}
            )
            self.token_counter.add(
                input_tokens,
                attributes={**attributes, "token_type": "input"}
            )
            self.token_counter.add(
                output_tokens,
                attributes={**attributes, "token_type": "output"}
            )

            self.token_histogram.record(total_tokens, attributes=attributes)

            # Update session metrics
            with self._lock:
                self._total_input_tokens += input_tokens
                self._total_output_tokens += output_tokens

            logger.debug(f"Tracked tokens: {input_tokens}+{output_tokens} for {model}")
        except Exception as e:
            logger.error(f"Failed to track tokens: {e}")

    def track_cost(
        self,
        total_cost: float,
        model: str,
        operation_type: str = "unknown",
    ) -> None:
        """
        Track cost without full completion details.

        Useful for cost-only tracking or when token counts aren't available.

        Args:
            total_cost: Total cost in USD
            model: Model identifier
            operation_type: Type of operation
        """
        try:
            attributes = {
                "model": model,
                "operation_type": operation_type,
            }

            self.cost_counter.add(total_cost, attributes=attributes)

            # Update session metrics
            with self._lock:
                self._total_cost += total_cost

            logger.debug(f"Tracked cost: ${total_cost:.4f} for {model}")
        except Exception as e:
            logger.error(f"Failed to track cost: {e}")

    def get_session_stats(self) -> Dict[str, Any]:
        """
        Get current session statistics.

        Returns:
            Dictionary containing session metrics:
            - total_cost: Total cost in USD
            - total_completions: Number of completions
            - total_input_tokens: Total input tokens
            - total_output_tokens: Total output tokens
            - total_tokens: Total tokens (input + output)
        """
        with self._lock:
            return {
                "total_cost": self._total_cost,
                "total_completions": self._completion_count,
                "total_input_tokens": self._total_input_tokens,
                "total_output_tokens": self._total_output_tokens,
                "total_tokens": self._total_input_tokens + self._total_output_tokens,
            }

    def shutdown(self, timeout: int = 30) -> None:
        """
        Gracefully shutdown the client and flush all telemetry.

        Args:
            timeout: Maximum time to wait for flush (seconds)
        """
        logger.info("Shutting down OTLP client...")

        try:
            # Flush traces
            if hasattr(self, 'tracer'):
                trace_provider = trace.get_tracer_provider()
                if hasattr(trace_provider, 'force_flush'):
                    trace_provider.force_flush(timeout_millis=timeout * 1000)

            # Flush metrics
            if hasattr(self, 'meter'):
                meter_provider = otel_metrics.get_meter_provider()
                if hasattr(meter_provider, 'force_flush'):
                    meter_provider.force_flush(timeout_millis=timeout * 1000)

            logger.info("OTLP client shutdown complete")
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")


def create_client_from_env() -> OTLPClient:
    """
    Create an OTLP client from environment variables.

    Environment Variables:
        OTLP_ENDPOINT: OTLP endpoint URL (default: http://localhost:4317)
        SERVICE_NAME: Service name (default: ai-dev-tool)
        AI_TOOL_NAME: Tool name (default: generic-ai-tool)
        AI_TOOL_PROVIDER: Tool provider (optional)
        AI_TOOL_VERSION: Tool version (optional)
        USER_ID: User identifier (optional)
        USER_TEAM: User team (optional)
        PROJECT_NAME: Project name (optional)
        PROJECT_REPOSITORY: Repository path (optional)
        ENVIRONMENT: Deployment environment (default: development)
        OTLP_INSECURE: Use insecure connection (default: true)

    Returns:
        Configured OTLPClient instance
    """
    return OTLPClient(
        endpoint=os.getenv("OTLP_ENDPOINT", "http://localhost:4317"),
        service_name=os.getenv("SERVICE_NAME", "ai-dev-tool"),
        tool_name=os.getenv("AI_TOOL_NAME", "generic-ai-tool"),
        tool_provider=os.getenv("AI_TOOL_PROVIDER"),
        tool_version=os.getenv("AI_TOOL_VERSION"),
        user_id=os.getenv("USER_ID"),
        user_team=os.getenv("USER_TEAM"),
        project_name=os.getenv("PROJECT_NAME"),
        project_repository=os.getenv("PROJECT_REPOSITORY"),
        environment=os.getenv("ENVIRONMENT", "development"),
        insecure=os.getenv("OTLP_INSECURE", "true").lower() == "true",
    )
