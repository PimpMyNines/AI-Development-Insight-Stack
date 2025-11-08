"""
OpenAI Wrapper with Automatic OpenTelemetry Integration
Drop-in replacement for the openai library with built-in telemetry.
"""

from openai_wrapper import OpenAI, AsyncOpenAI

__version__ = "1.0.0"
__all__ = ["OpenAI", "AsyncOpenAI"]
