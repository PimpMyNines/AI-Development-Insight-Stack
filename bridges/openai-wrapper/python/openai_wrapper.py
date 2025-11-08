"""
OpenAI Wrapper with Automatic OpenTelemetry Integration
Drop-in replacement for the openai library with built-in telemetry.

Usage:
    import openai_wrapper as openai
    client = openai.OpenAI()
    # All API calls automatically send telemetry!
"""
import os
import time
import functools
from typing import Any, Optional, Dict
from contextlib import contextmanager

# Import the real openai library
import openai
from openai import OpenAI, AsyncOpenAI
from openai.types.chat import ChatCompletion
from openai.types import Completion

# OpenTelemetry imports
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.trace import Status, StatusCode

# Local imports
from pricing import calculate_openai_cost


# Configuration from environment variables
OTLP_ENDPOINT = os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT', 'http://localhost:4317')
USER_ID = os.getenv('AI_TOOL_USER_ID', 'unknown-user')
PROJECT_NAME = os.getenv('AI_TOOL_PROJECT_NAME', 'unknown-project')
SERVICE_NAME = os.getenv('OTEL_SERVICE_NAME', 'openai-api')

# Flag to prevent double-initialization
_initialized = False
_tracer: Optional[trace.Tracer] = None


def _initialize_telemetry():
    """Initialize OpenTelemetry with OTLP exporter."""
    global _initialized, _tracer

    if _initialized:
        return

    # Create resource attributes
    resource = Resource.create({
        "service.name": SERVICE_NAME,
        "ai.tool.name": "openai-api",
        "ai.tool.provider": "openai",
        "user.id": USER_ID,
        "project.name": PROJECT_NAME,
    })

    # Create tracer provider
    provider = TracerProvider(resource=resource)

    # Create OTLP exporter
    otlp_exporter = OTLPSpanExporter(
        endpoint=OTLP_ENDPOINT,
        insecure=True  # Use TLS in production
    )

    # Add span processor
    provider.add_span_processor(BatchSpanProcessor(otlp_exporter))

    # Set as global tracer provider
    trace.set_tracer_provider(provider)

    # Get tracer
    _tracer = trace.get_tracer(__name__)

    _initialized = True


def _get_tracer() -> trace.Tracer:
    """Get the OpenTelemetry tracer, initializing if needed."""
    if not _initialized:
        _initialize_telemetry()
    return _tracer


@contextmanager
def _create_span(operation_name: str, attributes: Optional[Dict[str, Any]] = None):
    """
    Create an OpenTelemetry span with error handling.

    Args:
        operation_name: Name of the operation (e.g., "chat.completions.create")
        attributes: Optional attributes to add to the span
    """
    tracer = _get_tracer()
    span = tracer.start_span(operation_name)

    try:
        # Add attributes
        if attributes:
            for key, value in attributes.items():
                if value is not None:
                    span.set_attribute(key, value)

        yield span

        # Mark as successful
        span.set_status(Status(StatusCode.OK))

    except Exception as e:
        # Record error
        span.set_status(Status(StatusCode.ERROR, str(e)))
        span.record_exception(e)
        raise

    finally:
        span.end()


def _extract_usage_and_cost(response: Any, model: str) -> Dict[str, Any]:
    """
    Extract token usage and calculate cost from OpenAI API response.

    Args:
        response: OpenAI API response object
        model: Model name used

    Returns:
        Dictionary with usage and cost information
    """
    result = {
        "ai.cost.model": model,
        "ai.cost.input_tokens": 0,
        "ai.cost.output_tokens": 0,
        "ai.cost.total_cost": 0.0,
    }

    # Extract usage from response
    if hasattr(response, 'usage') and response.usage:
        result["ai.cost.input_tokens"] = getattr(response.usage, 'prompt_tokens', 0)
        result["ai.cost.output_tokens"] = getattr(response.usage, 'completion_tokens', 0)

        # Calculate cost
        try:
            result["ai.cost.total_cost"] = calculate_openai_cost(
                model=model,
                input_tokens=result["ai.cost.input_tokens"],
                output_tokens=result["ai.cost.output_tokens"]
            )
        except Exception as e:
            print(f"Warning: Failed to calculate cost: {e}")
            result["ai.cost.total_cost"] = 0.0

    return result


def _wrap_chat_completion_create(original_method):
    """Wrap chat.completions.create to add telemetry."""

    @functools.wraps(original_method)
    def wrapper(*args, **kwargs):
        # Extract model from kwargs or args
        model = kwargs.get('model') or (args[0] if args else 'unknown')

        # Track timing
        start_time = time.time()

        try:
            # Call original method
            response = original_method(*args, **kwargs)

            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000

            # Extract usage and cost
            usage_data = _extract_usage_and_cost(response, model)

            # Create span with telemetry
            with _create_span("openai.chat.completions.create", {
                **usage_data,
                "ai.operation": "chat.completion",
                "duration_ms": duration_ms,
            }):
                pass

            return response

        except Exception as e:
            # Record error with span
            duration_ms = (time.time() - start_time) * 1000
            with _create_span("openai.chat.completions.create", {
                "ai.cost.model": model,
                "ai.operation": "chat.completion",
                "duration_ms": duration_ms,
                "error": str(e),
                "error.type": type(e).__name__,
            }):
                pass
            raise

    return wrapper


def _wrap_async_chat_completion_create(original_method):
    """Wrap async chat.completions.create to add telemetry."""

    @functools.wraps(original_method)
    async def wrapper(*args, **kwargs):
        # Extract model from kwargs or args
        model = kwargs.get('model') or (args[0] if args else 'unknown')

        # Track timing
        start_time = time.time()

        try:
            # Call original method
            response = await original_method(*args, **kwargs)

            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000

            # Extract usage and cost
            usage_data = _extract_usage_and_cost(response, model)

            # Create span with telemetry
            with _create_span("openai.chat.completions.create", {
                **usage_data,
                "ai.operation": "chat.completion",
                "duration_ms": duration_ms,
            }):
                pass

            return response

        except Exception as e:
            # Record error with span
            duration_ms = (time.time() - start_time) * 1000
            with _create_span("openai.chat.completions.create", {
                "ai.cost.model": model,
                "ai.operation": "chat.completion",
                "duration_ms": duration_ms,
                "error": str(e),
                "error.type": type(e).__name__,
            }):
                pass
            raise

    return wrapper


def _wrap_completion_create(original_method):
    """Wrap completions.create to add telemetry."""

    @functools.wraps(original_method)
    def wrapper(*args, **kwargs):
        model = kwargs.get('model') or (args[0] if args else 'unknown')
        start_time = time.time()

        try:
            response = original_method(*args, **kwargs)
            duration_ms = (time.time() - start_time) * 1000
            usage_data = _extract_usage_and_cost(response, model)

            with _create_span("openai.completions.create", {
                **usage_data,
                "ai.operation": "completion",
                "duration_ms": duration_ms,
            }):
                pass

            return response

        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            with _create_span("openai.completions.create", {
                "ai.cost.model": model,
                "ai.operation": "completion",
                "duration_ms": duration_ms,
                "error": str(e),
                "error.type": type(e).__name__,
            }):
                pass
            raise

    return wrapper


def _wrap_embeddings_create(original_method):
    """Wrap embeddings.create to add telemetry."""

    @functools.wraps(original_method)
    def wrapper(*args, **kwargs):
        model = kwargs.get('model') or (args[0] if args else 'unknown')
        start_time = time.time()

        try:
            response = original_method(*args, **kwargs)
            duration_ms = (time.time() - start_time) * 1000
            usage_data = _extract_usage_and_cost(response, model)

            with _create_span("openai.embeddings.create", {
                **usage_data,
                "ai.operation": "embedding",
                "duration_ms": duration_ms,
            }):
                pass

            return response

        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            with _create_span("openai.embeddings.create", {
                "ai.cost.model": model,
                "ai.operation": "embedding",
                "duration_ms": duration_ms,
                "error": str(e),
                "error.type": type(e).__name__,
            }):
                pass
            raise

    return wrapper


class TelemetryOpenAI(OpenAI):
    """OpenAI client with automatic telemetry."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _initialize_telemetry()

        # Wrap chat completions
        if hasattr(self.chat, 'completions'):
            original_create = self.chat.completions.create
            self.chat.completions.create = _wrap_chat_completion_create(original_create)

        # Wrap completions
        if hasattr(self, 'completions'):
            original_create = self.completions.create
            self.completions.create = _wrap_completion_create(original_create)

        # Wrap embeddings
        if hasattr(self, 'embeddings'):
            original_create = self.embeddings.create
            self.embeddings.create = _wrap_embeddings_create(original_create)


class TelemetryAsyncOpenAI(AsyncOpenAI):
    """Async OpenAI client with automatic telemetry."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _initialize_telemetry()

        # Wrap async chat completions
        if hasattr(self.chat, 'completions'):
            original_create = self.chat.completions.create
            self.chat.completions.create = _wrap_async_chat_completion_create(original_create)


# Export wrapped clients as drop-in replacements
OpenAI = TelemetryOpenAI
AsyncOpenAI = TelemetryAsyncOpenAI

# Re-export everything else from openai
__all__ = [
    'OpenAI',
    'AsyncOpenAI',
]

# Make all other openai exports available
import sys
_openai_module = sys.modules['openai']
for attr in dir(_openai_module):
    if not attr.startswith('_') and attr not in __all__:
        globals()[attr] = getattr(_openai_module, attr)
