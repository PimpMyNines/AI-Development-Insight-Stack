"""
OpenAI Pricing Calculator
Loads pricing from pricing-table.yaml and calculates costs based on token usage.
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Optional, Tuple
from threading import Lock


class PricingCalculator:
    """Thread-safe pricing calculator for OpenAI models."""

    def __init__(self, pricing_file: Optional[str] = None):
        """
        Initialize the pricing calculator.

        Args:
            pricing_file: Path to pricing-table.yaml. If None, uses default location.
        """
        self._pricing_data: Optional[Dict] = None
        self._lock = Lock()
        self._pricing_file = pricing_file or self._get_default_pricing_file()

    def _get_default_pricing_file(self) -> str:
        """Get the default pricing table file location."""
        # Default: ../../../configs/pricing/pricing-table.yaml
        current_dir = Path(__file__).parent
        pricing_file = current_dir / ".." / ".." / ".." / "configs" / "pricing" / "pricing-table.yaml"
        return str(pricing_file.resolve())

    def _load_pricing_data(self) -> Dict:
        """Load pricing data from YAML file (cached in memory)."""
        with self._lock:
            if self._pricing_data is not None:
                return self._pricing_data

            try:
                with open(self._pricing_file, 'r') as f:
                    self._pricing_data = yaml.safe_load(f)
                return self._pricing_data
            except FileNotFoundError:
                # Fallback to default pricing if file not found
                return self._get_default_pricing()
            except Exception as e:
                print(f"Warning: Failed to load pricing table: {e}. Using defaults.")
                return self._get_default_pricing()

    def _get_default_pricing(self) -> Dict:
        """Return default pricing structure if file cannot be loaded."""
        return {
            'openai_models': {
                'gpt-4-turbo': {
                    'input_price_per_mtok': 10.00,
                    'output_price_per_mtok': 30.00
                },
                'gpt-4': {
                    'input_price_per_mtok': 30.00,
                    'output_price_per_mtok': 60.00
                },
                'gpt-3.5-turbo': {
                    'input_price_per_mtok': 0.50,
                    'output_price_per_mtok': 1.50
                }
            },
            'default_pricing': {
                'unknown_model': {
                    'input_price_per_mtok': 1.00,
                    'output_price_per_mtok': 2.00
                }
            },
            'calculation_rules': {
                'precision_decimals': 4
            }
        }

    def _normalize_model_name(self, model: str) -> str:
        """
        Normalize model name for pricing lookup.

        Handles variations like:
        - gpt-4-0613 -> gpt-4
        - gpt-4-1106-preview -> gpt-4-turbo
        - gpt-3.5-turbo-0125 -> gpt-3.5-turbo
        """
        model = model.lower().strip()

        # GPT-4 variants
        if 'gpt-4' in model:
            if any(x in model for x in ['1106', 'turbo', 'preview', 'vision']):
                return 'gpt-4-turbo'
            elif '32k' in model:
                return 'gpt-4-32k'
            else:
                return 'gpt-4'

        # GPT-3.5 variants
        if 'gpt-3.5' in model:
            if '16k' in model:
                return 'gpt-3.5-turbo-16k'
            else:
                return 'gpt-3.5-turbo'

        # Return as-is for other models
        return model

    def get_model_pricing(self, model: str) -> Tuple[float, float]:
        """
        Get input and output pricing for a model.

        Args:
            model: Model name (e.g., 'gpt-4', 'gpt-3.5-turbo')

        Returns:
            Tuple of (input_price_per_mtok, output_price_per_mtok)
        """
        pricing_data = self._load_pricing_data()
        normalized_model = self._normalize_model_name(model)

        # Look in openai_models section
        openai_models = pricing_data.get('openai_models', {})
        if normalized_model in openai_models:
            model_pricing = openai_models[normalized_model]
            return (
                model_pricing.get('input_price_per_mtok', 1.00),
                model_pricing.get('output_price_per_mtok', 2.00)
            )

        # Fallback to default pricing
        default_pricing = pricing_data.get('default_pricing', {}).get('unknown_model', {})
        return (
            default_pricing.get('input_price_per_mtok', 1.00),
            default_pricing.get('output_price_per_mtok', 2.00)
        )

    def calculate_cost(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """
        Calculate total cost for a request.

        Args:
            model: Model name
            input_tokens: Number of prompt tokens
            output_tokens: Number of completion tokens

        Returns:
            Total cost in USD
        """
        input_price, output_price = self.get_model_pricing(model)

        # Calculate cost (prices are per million tokens)
        input_cost = (input_tokens / 1_000_000) * input_price
        output_cost = (output_tokens / 1_000_000) * output_price
        total_cost = input_cost + output_cost

        # Round to precision specified in config (default: 4 decimals)
        pricing_data = self._load_pricing_data()
        precision = pricing_data.get('calculation_rules', {}).get('precision_decimals', 4)

        return round(total_cost, precision)

    def get_model_info(self, model: str) -> Dict:
        """
        Get full pricing information for a model.

        Args:
            model: Model name

        Returns:
            Dictionary with model pricing details
        """
        pricing_data = self._load_pricing_data()
        normalized_model = self._normalize_model_name(model)

        openai_models = pricing_data.get('openai_models', {})
        if normalized_model in openai_models:
            return openai_models[normalized_model]

        return pricing_data.get('default_pricing', {}).get('unknown_model', {})


# Global singleton instance for efficient reuse
_pricing_calculator: Optional[PricingCalculator] = None
_calculator_lock = Lock()


def get_pricing_calculator() -> PricingCalculator:
    """Get or create the global pricing calculator instance."""
    global _pricing_calculator

    with _calculator_lock:
        if _pricing_calculator is None:
            _pricing_calculator = PricingCalculator()
        return _pricing_calculator


def calculate_openai_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """
    Convenience function to calculate OpenAI API cost.

    Args:
        model: Model name
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens

    Returns:
        Total cost in USD
    """
    calculator = get_pricing_calculator()
    return calculator.calculate_cost(model, input_tokens, output_tokens)
