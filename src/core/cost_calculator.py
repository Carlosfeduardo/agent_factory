"""
Cost calculation utilities for different LLM models.

Provides functionality to calculate costs based on token usage and model pricing.
"""

from typing import Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


# OpenAI pricing as of 2024 (USD per 1K tokens)
# Updated pricing - always check OpenAI's latest pricing page
OPENAI_PRICING = {
    "gpt-4": {
        "input": 0.03,   # $0.03 per 1K input tokens
        "output": 0.06   # $0.06 per 1K output tokens
    },
    "gpt-4-turbo": {
        "input": 0.01,   # $0.01 per 1K input tokens
        "output": 0.03   # $0.03 per 1K output tokens
    },
    "gpt-4-turbo-preview": {
        "input": 0.01,   # $0.01 per 1K input tokens
        "output": 0.03   # $0.03 per 1K output tokens
    },
    "gpt-4o": {
        "input": 0.005,  # $0.005 per 1K input tokens
        "output": 0.015  # $0.015 per 1K output tokens
    },
    "gpt-4o-mini": {
        "input": 0.00015,  # $0.00015 per 1K input tokens
        "output": 0.0006   # $0.0006 per 1K output tokens
    },
    "gpt-3.5-turbo": {
        "input": 0.0015,  # $0.0015 per 1K input tokens
        "output": 0.002   # $0.002 per 1K output tokens
    },
    "gpt-3.5-turbo-16k": {
        "input": 0.003,   # $0.003 per 1K input tokens
        "output": 0.004   # $0.004 per 1K output tokens
    }
}


class CostCalculator:
    """Calculate costs for LLM API usage"""
    
    @staticmethod
    def get_model_pricing(model_name: str) -> Optional[Dict[str, float]]:
        """Get pricing information for a model"""
        # Normalize model name - handle different variations
        normalized_name = model_name.lower()
        
        # Direct match first
        if normalized_name in OPENAI_PRICING:
            return OPENAI_PRICING[normalized_name]
        
        # Try to find partial matches for model variations
        for pricing_model in OPENAI_PRICING:
            if pricing_model in normalized_name or normalized_name in pricing_model:
                return OPENAI_PRICING[pricing_model]
        
        # Default fallback to GPT-4 pricing for unknown models
        logger.warning(f"Unknown model '{model_name}', using GPT-4 pricing as fallback")
        return OPENAI_PRICING["gpt-4"]
    
    @staticmethod
    def calculate_cost(model_name: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate the total cost for a model usage"""
        pricing = CostCalculator.get_model_pricing(model_name)
        
        if not pricing:
            logger.error(f"No pricing found for model '{model_name}'")
            return 0.0
        
        # Calculate cost (pricing is per 1K tokens)
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        total_cost = input_cost + output_cost
        
        logger.debug(f"Cost calculation for {model_name}: "
                    f"Input: {input_tokens} tokens (${input_cost:.6f}), "
                    f"Output: {output_tokens} tokens (${output_cost:.6f}), "
                    f"Total: ${total_cost:.6f}")
        
        return round(total_cost, 6)  # Round to 6 decimal places for precision
    
    @staticmethod
    def estimate_input_tokens(text: str) -> int:
        """
        Rough estimation of input tokens for planning purposes.
        This is a simple approximation - actual tokenization may vary.
        """
        # GPT models typically use ~4 characters per token on average
        # This is a rough estimate - actual tokenization depends on the specific tokenizer
        estimated_tokens = len(text) // 4
        return max(1, estimated_tokens)  # At least 1 token
    
    @staticmethod
    def get_all_model_pricing() -> Dict[str, Dict[str, float]]:
        """Get all available model pricing information"""
        return OPENAI_PRICING.copy()
    
    @staticmethod
    def format_cost(cost_usd: float) -> str:
        """Format cost for display"""
        if cost_usd < 0.001:
            return f"${cost_usd:.6f}"
        elif cost_usd < 0.01:
            return f"${cost_usd:.4f}"
        else:
            return f"${cost_usd:.2f}"
    
    @staticmethod
    def extract_tokens_from_openai_response(response) -> Tuple[int, int]:
        """
        Extract token usage from OpenAI API response.
        Returns (input_tokens, output_tokens)
        """
        try:
            # Check if response has usage information (from OpenAI API)
            if hasattr(response, 'response_metadata') and 'token_usage' in response.response_metadata:
                usage = response.response_metadata['token_usage']
                input_tokens = usage.get('prompt_tokens', 0)
                output_tokens = usage.get('completion_tokens', 0)
                return input_tokens, output_tokens
            
            # Alternative location for usage information
            elif hasattr(response, 'usage'):
                usage = response.usage
                input_tokens = usage.prompt_tokens if hasattr(usage, 'prompt_tokens') else 0
                output_tokens = usage.completion_tokens if hasattr(usage, 'completion_tokens') else 0
                return input_tokens, output_tokens
            
            # If no usage info available, try to estimate
            elif hasattr(response, 'content'):
                input_tokens = 0  # Cannot estimate input without original prompt
                output_tokens = CostCalculator.estimate_input_tokens(response.content)
                logger.warning("No token usage info in response, using estimation")
                return input_tokens, output_tokens
            
        except Exception as e:
            logger.error(f"Error extracting tokens from response: {e}")
        
        return 0, 0
