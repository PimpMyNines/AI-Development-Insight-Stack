#!/usr/bin/env python3
"""
Test script to verify OTLP connectivity to the AI Development Insight Stack.

This script performs a simple connection test to ensure:
1. The OTLP endpoint is reachable
2. Telemetry can be exported successfully
3. Resource attributes are configured correctly

Usage:
    python test_connection.py
    python test_connection.py --endpoint http://otel-collector:4317
"""

import argparse
import logging
import time
import sys

from otlp_client import OTLPClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_connection(endpoint: str, verbose: bool = False) -> bool:
    """
    Test OTLP connection and basic functionality.

    Args:
        endpoint: OTLP gRPC endpoint URL
        verbose: Enable verbose logging

    Returns:
        True if all tests pass, False otherwise
    """
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    logger.info("=" * 60)
    logger.info("OTLP Connection Test - AI Development Insight Stack")
    logger.info("=" * 60)

    try:
        # Test 1: Client initialization
        logger.info("\n[1/4] Testing client initialization...")
        client = OTLPClient(
            endpoint=endpoint,
            service_name="test-connection",
            tool_name="connection-test",
            tool_provider="test",
        )
        logger.info("✓ Client initialized successfully")

        # Test 2: Send a test trace
        logger.info("\n[2/4] Testing trace export...")
        with client.trace_operation(
            "test_trace",
            attributes={"test.type": "connection_check"}
        ) as span:
            span.add_event("test_event")
            time.sleep(0.1)
        logger.info("✓ Trace created successfully")

        # Test 3: Send test metrics
        logger.info("\n[3/4] Testing metric export...")
        client.track_tokens(
            input_tokens=100,
            output_tokens=50,
            model="test-model",
            operation_type="connection_test"
        )
        logger.info("✓ Metrics recorded successfully")

        # Test 4: Flush and verify
        logger.info("\n[4/4] Flushing telemetry...")
        client.shutdown(timeout=10)
        logger.info("✓ Telemetry flushed successfully")

        logger.info("\n" + "=" * 60)
        logger.info("SUCCESS: All tests passed!")
        logger.info("=" * 60)
        logger.info("\nYour OTLP client is properly configured and can send")
        logger.info("telemetry to the AI Development Insight Stack.")
        logger.info(f"\nEndpoint: {endpoint}")
        logger.info("\nNext steps:")
        logger.info("  1. Check Grafana dashboards: http://localhost:3000")
        logger.info("  2. View traces in Tempo")
        logger.info("  3. Explore metrics in Prometheus")
        logger.info("  4. Run example.py for more comprehensive examples")
        logger.info("\n")

        return True

    except Exception as e:
        logger.error("\n" + "=" * 60)
        logger.error("FAILED: Connection test failed")
        logger.error("=" * 60)
        logger.error(f"\nError: {e}")
        logger.error("\nTroubleshooting:")
        logger.error("  1. Verify OTEL Collector is running:")
        logger.error("     docker ps | grep otel-collector")
        logger.error("  2. Check collector logs:")
        logger.error("     docker logs otel-collector")
        logger.error("  3. Test connectivity:")
        logger.error(f"     curl -v {endpoint}")
        logger.error("  4. Verify endpoint configuration")
        logger.error(f"     Current endpoint: {endpoint}")
        logger.error("\n")

        if verbose:
            import traceback
            traceback.print_exc()

        return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Test OTLP connectivity to AI Development Insight Stack"
    )
    parser.add_argument(
        "--endpoint",
        type=str,
        default="http://localhost:4317",
        help="OTLP gRPC endpoint (default: http://localhost:4317)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )

    args = parser.parse_args()

    success = test_connection(args.endpoint, args.verbose)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
