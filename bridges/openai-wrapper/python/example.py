"""
OpenAI Wrapper Example
Demonstrates drop-in replacement usage with automatic telemetry.
"""
import os
import asyncio

# Import the wrapper instead of regular openai
import openai_wrapper as openai


def sync_chat_completion_example():
    """Example: Synchronous chat completion with automatic telemetry."""
    print("\n=== Sync Chat Completion Example ===")

    # Works exactly like the regular openai library
    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "What is the capital of France?"}
            ],
            max_tokens=50
        )

        print(f"Response: {response.choices[0].message.content}")
        print(f"Tokens used: {response.usage.total_tokens}")
        print("✓ Telemetry sent automatically!")

    except Exception as e:
        print(f"Error: {e}")
        print("✓ Error telemetry sent automatically!")


async def async_chat_completion_example():
    """Example: Asynchronous chat completion with automatic telemetry."""
    print("\n=== Async Chat Completion Example ===")

    # Async client also works seamlessly
    client = openai.AsyncOpenAI(api_key=os.getenv('OPENAI_API_KEY'))

    try:
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": "Write a haiku about code."}
            ],
            max_tokens=50
        )

        print(f"Response: {response.choices[0].message.content}")
        print(f"Tokens used: {response.usage.total_tokens}")
        print("✓ Async telemetry sent automatically!")

    except Exception as e:
        print(f"Error: {e}")
        print("✓ Async error telemetry sent automatically!")


def embeddings_example():
    """Example: Creating embeddings with automatic telemetry."""
    print("\n=== Embeddings Example ===")

    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

    try:
        response = client.embeddings.create(
            model="text-embedding-ada-002",
            input="OpenTelemetry makes observability easy"
        )

        embedding = response.data[0].embedding
        print(f"Embedding dimensions: {len(embedding)}")
        print(f"Tokens used: {response.usage.total_tokens}")
        print("✓ Embedding telemetry sent automatically!")

    except Exception as e:
        print(f"Error: {e}")


def multiple_requests_example():
    """Example: Multiple requests to show cost tracking."""
    print("\n=== Multiple Requests Example (Cost Tracking) ===")

    client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

    questions = [
        "What is Python?",
        "What is JavaScript?",
        "What is Rust?"
    ]

    total_tokens = 0

    try:
        for i, question in enumerate(questions, 1):
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": question}],
                max_tokens=30
            )

            tokens = response.usage.total_tokens
            total_tokens += tokens
            print(f"{i}. {question[:30]}... - {tokens} tokens")

        print(f"\nTotal tokens across all requests: {total_tokens}")
        print("✓ All requests tracked with individual costs!")

    except Exception as e:
        print(f"Error: {e}")


def error_handling_example():
    """Example: Error handling with automatic error telemetry."""
    print("\n=== Error Handling Example ===")

    client = openai.OpenAI(api_key="invalid-key-for-demo")

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "This will fail"}]
        )
    except openai.AuthenticationError as e:
        print(f"Authentication error (expected): {type(e).__name__}")
        print("✓ Error details captured in telemetry!")
    except Exception as e:
        print(f"Unexpected error: {e}")
        print("✓ Error details captured in telemetry!")


def configuration_example():
    """Show configuration options via environment variables."""
    print("\n=== Configuration Example ===")
    print("Set these environment variables to configure telemetry:\n")
    print(f"OTEL_EXPORTER_OTLP_ENDPOINT={os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT', 'http://localhost:4317')}")
    print(f"AI_TOOL_USER_ID={os.getenv('AI_TOOL_USER_ID', 'unknown-user')}")
    print(f"AI_TOOL_PROJECT_NAME={os.getenv('AI_TOOL_PROJECT_NAME', 'unknown-project')}")
    print(f"OTEL_SERVICE_NAME={os.getenv('OTEL_SERVICE_NAME', 'openai-api')}")
    print("\nCurrent configuration:")
    print(f"  - Endpoint: {os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT', 'http://localhost:4317')}")
    print(f"  - User: {os.getenv('AI_TOOL_USER_ID', 'unknown-user')}")
    print(f"  - Project: {os.getenv('AI_TOOL_PROJECT_NAME', 'unknown-project')}")


def main():
    """Run all examples."""
    print("=" * 60)
    print("OpenAI Wrapper with Automatic Telemetry - Examples")
    print("=" * 60)

    # Check if API key is set
    if not os.getenv('OPENAI_API_KEY'):
        print("\n⚠️  OPENAI_API_KEY not set. Some examples will fail.")
        print("Set it with: export OPENAI_API_KEY='your-key-here'\n")

    # Show configuration
    configuration_example()

    # Run examples (comment out if no API key)
    if os.getenv('OPENAI_API_KEY'):
        sync_chat_completion_example()

        # Uncomment to test async
        # asyncio.run(async_chat_completion_example())

        embeddings_example()
        multiple_requests_example()

    # Always run error handling example (doesn't need valid key)
    error_handling_example()

    print("\n" + "=" * 60)
    print("✓ All examples complete!")
    print("Check Grafana dashboards to see telemetry data:")
    print("  - http://localhost:3000")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
