#!/usr/bin/env python3
"""
Validation script for OpenAI Wrapper
Checks that all components are properly configured and working.
"""
import os
import sys
from pathlib import Path


def check_python_version():
    """Check Python version is 3.8+"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor} (requires 3.8+)")
        return False


def check_dependencies():
    """Check required dependencies are installed"""
    print("\nChecking dependencies...")

    required = {
        'openai': 'OpenAI SDK',
        'yaml': 'PyYAML',
        'opentelemetry': 'OpenTelemetry',
        'grpc': 'gRPC',
    }

    all_ok = True
    for module, name in required.items():
        try:
            __import__(module)
            print(f"✓ {name}")
        except ImportError:
            print(f"✗ {name} (not installed)")
            all_ok = False

    return all_ok


def check_pricing_file():
    """Check pricing table exists"""
    print("\nChecking pricing table...")

    pricing_file = Path(__file__).parent / ".." / ".." / ".." / "configs" / "pricing" / "pricing-table.yaml"

    if pricing_file.exists():
        print(f"✓ Pricing table found: {pricing_file.resolve()}")
        return True
    else:
        print(f"⚠ Pricing table not found: {pricing_file.resolve()}")
        print("  (Will use default pricing)")
        return True  # Non-fatal


def check_environment_variables():
    """Check environment configuration"""
    print("\nChecking environment variables...")

    vars_to_check = {
        'OPENAI_API_KEY': ('required', 'OpenAI API key'),
        'OTEL_EXPORTER_OTLP_ENDPOINT': ('optional', 'OTLP endpoint'),
        'AI_TOOL_USER_ID': ('optional', 'User ID'),
        'AI_TOOL_PROJECT_NAME': ('optional', 'Project name'),
    }

    all_ok = True
    for var, (level, desc) in vars_to_check.items():
        value = os.getenv(var)
        if value:
            # Mask API key
            if 'KEY' in var:
                masked = value[:7] + '...' + value[-4:] if len(value) > 11 else '***'
                print(f"✓ {var}={masked}")
            else:
                print(f"✓ {var}={value}")
        else:
            if level == 'required':
                print(f"✗ {var} not set ({desc})")
                all_ok = False
            else:
                default = {
                    'OTEL_EXPORTER_OTLP_ENDPOINT': 'http://localhost:4317',
                    'AI_TOOL_USER_ID': 'unknown-user',
                    'AI_TOOL_PROJECT_NAME': 'unknown-project',
                }.get(var, 'not set')
                print(f"⚠ {var} not set (will use: {default})")

    return all_ok


def check_otlp_endpoint():
    """Check if OTEL Collector is reachable"""
    print("\nChecking OTLP endpoint...")

    endpoint = os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT', 'http://localhost:4317')

    # Parse endpoint
    if endpoint.startswith('http://'):
        host_port = endpoint[7:]
    elif endpoint.startswith('https://'):
        host_port = endpoint[8:]
    else:
        host_port = endpoint

    parts = host_port.split(':')
    host = parts[0]
    port = int(parts[1]) if len(parts) > 1 else 4317

    # Try to connect (basic check)
    import socket
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex((host, port))
        sock.close()

        if result == 0:
            print(f"✓ OTLP endpoint reachable: {endpoint}")
            return True
        else:
            print(f"✗ OTLP endpoint not reachable: {endpoint}")
            print(f"  Make sure OTEL Collector is running:")
            print(f"  docker compose up -d")
            return False
    except Exception as e:
        print(f"⚠ Could not check endpoint: {e}")
        return True  # Non-fatal


def test_import():
    """Test importing the wrapper"""
    print("\nTesting wrapper import...")

    try:
        import openai_wrapper
        print("✓ openai_wrapper imported successfully")

        # Check key exports
        if hasattr(openai_wrapper, 'OpenAI'):
            print("✓ OpenAI class available")
        if hasattr(openai_wrapper, 'AsyncOpenAI'):
            print("✓ AsyncOpenAI class available")

        return True
    except Exception as e:
        print(f"✗ Failed to import: {e}")
        return False


def test_pricing_calculator():
    """Test pricing calculator"""
    print("\nTesting pricing calculator...")

    try:
        from pricing import get_pricing_calculator

        calculator = get_pricing_calculator()

        # Test known model
        cost = calculator.calculate_cost('gpt-3.5-turbo', 1000, 500)
        print(f"✓ Cost calculation works: 1000 + 500 tokens = ${cost}")

        # Test model info
        info = calculator.get_model_info('gpt-4')
        print(f"✓ Model info retrieval works: gpt-4 = ${info.get('input_price_per_mtok')}/M input")

        return True
    except Exception as e:
        print(f"✗ Pricing calculator failed: {e}")
        return False


def main():
    """Run all validation checks"""
    print("=" * 60)
    print("OpenAI Wrapper - Validation")
    print("=" * 60)

    checks = [
        check_python_version(),
        check_dependencies(),
        check_pricing_file(),
        check_environment_variables(),
        check_otlp_endpoint(),
        test_import(),
        test_pricing_calculator(),
    ]

    print("\n" + "=" * 60)

    if all(checks):
        print("✓ All checks passed!")
        print("=" * 60)
        print("\nYou're ready to use the OpenAI wrapper!")
        print("Try running: python example.py")
        return 0
    else:
        print("⚠ Some checks failed")
        print("=" * 60)
        print("\nPlease fix the issues above before using the wrapper.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
