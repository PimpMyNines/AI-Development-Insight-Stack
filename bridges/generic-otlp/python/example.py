#!/usr/bin/env python3
"""
AI Development Insight Stack - Python OTLP Example
Demonstrates sending AI tool telemetry via OTLP to the monitoring stack.

This example shows how to:
1. Initialize the OTLP client
2. Track AI completions with full context
3. Track tokens and costs independently
4. Use tracing for custom operations
5. Get session statistics
6. Gracefully shutdown and flush telemetry

Usage:
    # Default (localhost)
    python example.py

    # Custom endpoint
    python example.py --endpoint http://otel-collector:4317

    # With environment variables
    export OTLP_ENDPOINT=http://otel-collector:4317
    export SERVICE_NAME=my-ai-tool
    export AI_TOOL_NAME=claude-code
    export USER_ID=john.doe@company.com
    export PROJECT_NAME=my-project
    python example.py

    # Run tests continuously
    python example.py --continuous --interval 5
"""

import argparse
import logging
import time
import random
from typing import List, Dict, Any

from otlp_client import OTLPClient, create_client_from_env

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Sample data for realistic examples
SAMPLE_PROMPTS = [
    "Write a Python function to calculate fibonacci numbers",
    "Create a REST API endpoint for user authentication",
    "Optimize this SQL query for better performance",
    "Implement a binary search tree in Python",
    "Write unit tests for the authentication module",
    "Debug this memory leak in the application",
    "Refactor this code to follow SOLID principles",
    "Create a Docker compose file for the application",
]

SAMPLE_RESPONSES = [
    "def fibonacci(n):\n    if n <= 1:\n        return n\n    return fibonacci(n-1) + fibonacci(n-2)",
    "@app.post('/api/auth/login')\nasync def login(credentials: LoginCredentials):\n    # Implementation here\n    pass",
    "SELECT * FROM users WHERE id = ? ORDER BY created_at DESC LIMIT 10",
    "class TreeNode:\n    def __init__(self, val):\n        self.val = val\n        self.left = None\n        self.right = None",
    "import unittest\n\nclass TestAuth(unittest.TestCase):\n    def test_login(self):\n        # Test implementation\n        pass",
    "# The memory leak is caused by circular references in the cache implementation...",
    "# Applying Single Responsibility Principle:\nclass UserService:\n    def __init__(self, repository):\n        self.repository = repository",
    "version: '3.8'\nservices:\n  app:\n    build: .\n    ports:\n      - '8000:8000'",
]

MODELS = [
    "claude-3-opus",
    "claude-3-sonnet",
    "gpt-4",
    "gpt-3.5-turbo",
    "gemini-pro",
]

COMPLETION_TYPES = ["code", "chat", "refactor", "debug", "test"]


def generate_sample_completion() -> Dict[str, Any]:
    """Generate a realistic sample AI completion."""
    prompt = random.choice(SAMPLE_PROMPTS)
    response = random.choice(SAMPLE_RESPONSES)
    model = random.choice(MODELS)
    completion_type = random.choice(COMPLETION_TYPES)

    # Generate realistic token counts based on text length
    tokens_in = len(prompt.split()) * 2  # Rough estimate
    tokens_out = len(response.split()) * 2

    # Generate realistic latency (100ms to 5s)
    latency_ms = random.uniform(100, 5000)

    # Calculate cost based on model and tokens
    cost_per_1k_input = 0.015 if "opus" in model else 0.003
    cost_per_1k_output = 0.075 if "opus" in model else 0.015
    cost = (tokens_in / 1000 * cost_per_1k_input) + (tokens_out / 1000 * cost_per_1k_output)

    return {
        "prompt": prompt,
        "response": response,
        "model": model,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "cost": cost,
        "latency_ms": latency_ms,
        "completion_type": completion_type,
    }


def example_basic_completion(client: OTLPClient) -> None:
    """Example 1: Track a basic AI completion."""
    logger.info("=" * 60)
    logger.info("Example 1: Basic Completion Tracking")
    logger.info("=" * 60)

    client.track_completion(
        prompt="Write a Python function to reverse a string",
        response="def reverse_string(s: str) -> str:\n    return s[::-1]",
        model="claude-3-sonnet",
        tokens_in=150,
        tokens_out=75,
        cost=0.0045,
        latency_ms=1250.5,
        completion_type="code",
    )

    logger.info("✓ Tracked basic completion")


def example_completion_with_context(client: OTLPClient) -> None:
    """Example 2: Track completion with full context."""
    logger.info("=" * 60)
    logger.info("Example 2: Completion with Full Context")
    logger.info("=" * 60)

    client.track_completion(
        prompt="Implement a binary search algorithm",
        response="def binary_search(arr, target):\n    left, right = 0, len(arr)-1\n    ...",
        model="gpt-4",
        tokens_in=200,
        tokens_out=150,
        cost=0.012,
        latency_ms=2500.0,
        completion_type="code",
        request_id="req_abc123xyz",
        session_id="session_789def",
        additional_attributes={
            "user.preference": "verbose",
            "code.language": "python",
            "task.difficulty": "medium",
        }
    )

    logger.info("✓ Tracked completion with full context")


def example_token_tracking(client: OTLPClient) -> None:
    """Example 3: Track tokens without full completion."""
    logger.info("=" * 60)
    logger.info("Example 3: Lightweight Token Tracking")
    logger.info("=" * 60)

    # Useful when you only have token counts
    client.track_tokens(
        input_tokens=500,
        output_tokens=250,
        model="claude-3-opus",
        operation_type="chat"
    )

    logger.info("✓ Tracked tokens only")


def example_cost_tracking(client: OTLPClient) -> None:
    """Example 4: Track costs independently."""
    logger.info("=" * 60)
    logger.info("Example 4: Cost-Only Tracking")
    logger.info("=" * 60)

    # Useful when you have actual billing data
    client.track_cost(
        total_cost=0.0234,
        model="gpt-3.5-turbo",
        operation_type="embedding"
    )

    logger.info("✓ Tracked cost only")


def example_custom_tracing(client: OTLPClient) -> None:
    """Example 5: Use custom tracing for operations."""
    logger.info("=" * 60)
    logger.info("Example 5: Custom Operation Tracing")
    logger.info("=" * 60)

    # Trace a custom operation
    with client.trace_operation(
        "data_preprocessing",
        attributes={
            "data.source": "api",
            "data.size_mb": 10.5,
            "operation.type": "transform"
        }
    ) as span:
        # Simulate some work
        time.sleep(0.1)
        span.add_event("preprocessing_started")
        time.sleep(0.1)
        span.add_event("preprocessing_completed", attributes={"rows_processed": 1000})

    logger.info("✓ Traced custom operation")


def example_batch_completions(client: OTLPClient, count: int = 5) -> None:
    """Example 6: Track multiple completions in batch."""
    logger.info("=" * 60)
    logger.info(f"Example 6: Batch Tracking ({count} completions)")
    logger.info("=" * 60)

    for i in range(count):
        completion = generate_sample_completion()
        client.track_completion(**completion)
        logger.info(f"  [{i+1}/{count}] Tracked: {completion['model']} - {completion['completion_type']}")

    logger.info(f"✓ Tracked {count} completions")


def example_session_statistics(client: OTLPClient) -> None:
    """Example 7: Get session statistics."""
    logger.info("=" * 60)
    logger.info("Example 7: Session Statistics")
    logger.info("=" * 60)

    stats = client.get_session_stats()

    logger.info(f"Session Statistics:")
    logger.info(f"  Total Completions: {stats['total_completions']}")
    logger.info(f"  Total Cost: ${stats['total_cost']:.4f}")
    logger.info(f"  Total Tokens: {stats['total_tokens']:,}")
    logger.info(f"    - Input: {stats['total_input_tokens']:,}")
    logger.info(f"    - Output: {stats['total_output_tokens']:,}")

    if stats['total_completions'] > 0:
        avg_cost = stats['total_cost'] / stats['total_completions']
        avg_tokens = stats['total_tokens'] / stats['total_completions']
        logger.info(f"  Average Cost per Completion: ${avg_cost:.4f}")
        logger.info(f"  Average Tokens per Completion: {avg_tokens:.1f}")


def example_error_handling(client: OTLPClient) -> None:
    """Example 8: Error handling in traces."""
    logger.info("=" * 60)
    logger.info("Example 8: Error Handling")
    logger.info("=" * 60)

    try:
        with client.trace_operation(
            "failing_operation",
            attributes={"operation.expected_to_fail": True}
        ):
            # Simulate an error
            raise ValueError("Example error for demonstration")
    except ValueError as e:
        logger.info(f"✓ Error was properly traced: {e}")


def run_all_examples(client: OTLPClient) -> None:
    """Run all examples sequentially."""
    logger.info("\n" + "=" * 60)
    logger.info("AI Development Insight Stack - Python OTLP Examples")
    logger.info("=" * 60 + "\n")

    # Run examples
    example_basic_completion(client)
    time.sleep(0.5)

    example_completion_with_context(client)
    time.sleep(0.5)

    example_token_tracking(client)
    time.sleep(0.5)

    example_cost_tracking(client)
    time.sleep(0.5)

    example_custom_tracing(client)
    time.sleep(0.5)

    example_batch_completions(client, count=3)
    time.sleep(0.5)

    example_error_handling(client)
    time.sleep(0.5)

    example_session_statistics(client)


def run_continuous(client: OTLPClient, interval: int = 10) -> None:
    """Run continuous telemetry generation for testing."""
    logger.info("\n" + "=" * 60)
    logger.info(f"Continuous Mode - Generating telemetry every {interval}s")
    logger.info("Press Ctrl+C to stop")
    logger.info("=" * 60 + "\n")

    iteration = 0
    try:
        while True:
            iteration += 1
            logger.info(f"\n[Iteration {iteration}] Generating sample telemetry...")

            # Generate 1-3 random completions
            count = random.randint(1, 3)
            for _ in range(count):
                completion = generate_sample_completion()
                client.track_completion(**completion)

            # Show stats every 5 iterations
            if iteration % 5 == 0:
                stats = client.get_session_stats()
                logger.info(f"\nCumulative Stats: {stats['total_completions']} completions, "
                          f"${stats['total_cost']:.4f} total cost")

            time.sleep(interval)

    except KeyboardInterrupt:
        logger.info("\n\nStopping continuous mode...")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Python OTLP Client Example for AI Development Insight Stack"
    )
    parser.add_argument(
        "--endpoint",
        type=str,
        help="OTLP gRPC endpoint (default: http://localhost:4317 or OTLP_ENDPOINT env var)"
    )
    parser.add_argument(
        "--service-name",
        type=str,
        help="Service name for telemetry (default: ai-dev-tool or SERVICE_NAME env var)"
    )
    parser.add_argument(
        "--tool-name",
        type=str,
        help="AI tool name (default: python-example or AI_TOOL_NAME env var)"
    )
    parser.add_argument(
        "--continuous",
        action="store_true",
        help="Run continuously, generating sample telemetry"
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=10,
        help="Interval in seconds for continuous mode (default: 10)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )

    args = parser.parse_args()

    # Configure logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Create client
    if args.endpoint or args.service_name or args.tool_name:
        # Create client with CLI arguments
        client = OTLPClient(
            endpoint=args.endpoint or "http://localhost:4317",
            service_name=args.service_name or "ai-dev-tool",
            tool_name=args.tool_name or "python-example",
            tool_provider="example",
            environment="development",
        )
    else:
        # Create client from environment variables
        client = create_client_from_env()

    try:
        if args.continuous:
            run_continuous(client, args.interval)
        else:
            run_all_examples(client)

        # Wait a bit for telemetry to be exported
        logger.info("\nWaiting for telemetry export...")
        time.sleep(5)

    finally:
        # Gracefully shutdown
        logger.info("\nShutting down client...")
        client.shutdown()
        logger.info("Done!\n")


if __name__ == "__main__":
    main()
