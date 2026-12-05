import os
from typing import List, Optional

from google import genai
from google.genai.errors import APIError


class GeminiAnalyzer:
    def __init__(self, api_key: Optional[str] = None):
        api_key = api_key or os.environ.get("GEMINI_API_KEY")
        self.client = genai.Client(api_key=api_key) if api_key else None

    def is_available(self) -> bool:
        return self.client is not None

    def _generate(self, prompt: str) -> str:
        try:
            response = self.client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt,
            )
            return response.text or "Gemini returned no text."
        except APIError as error:
            if error.code == 429:
                return "❌ Gemini's request limit was reached. Please try again later."
            return f"❌ Gemini could not complete the request (HTTP {error.code})."
        except Exception:
            return "❌ Could not connect to Gemini. Please try again."

    def analyze_trade(self, trade_data: dict) -> str:
        if not self.is_available():
            return "❌ Gemini AI not configured. Set GEMINI_API_KEY environment variable."

        prompt = f"""
        As an expert trading analyst, analyze this trade and provide insights:

        Trade Details:
        - Symbol: {trade_data['symbol']}
        - Type: {trade_data['trade_type']}
        - Entry Price: ${trade_data['entry_price']:.2f}
        - Exit Price: ${trade_data['exit_price']:.2f}
        - Quantity: {trade_data['quantity']}
        - Entry Date: {trade_data['entry_date']}
        - Exit Date: {trade_data['exit_date']}
        - Strategy: {trade_data['strategy'] or 'Not specified'}
        - Notes: {trade_data['notes'] or 'None'}
        - P&L: ${trade_data['pnl']:.2f} ({trade_data['pnl_percent']:.2f}%)

        Provide:
        1. Quick assessment (Good/Bad/Neutral)
        2. Key observations
        3. Risk management feedback
        4. Suggestions for improvement
        Keep it concise and actionable.
        """

        return self._generate(prompt)

    def analyze_portfolio(self, trades: List[dict], stats: dict) -> str:
        if not self.is_available():
            return "❌ Gemini AI not configured. Set GEMINI_API_KEY environment variable."

        trades_summary = "\n".join([
            f"- {t['symbol']} {t['trade_type']}: ${t['pnl']:.2f} ({t['pnl_percent']:.1f}%)"
            for t in trades[-10:]  # Last 10 trades
        ])

        prompt = f"""
        As a trading coach, analyze this trading performance:

        Portfolio Stats:
        - Total Trades: {stats['total_trades']}
        - Win Rate: {stats['win_rate']:.1f}%
        - Total P&L: ${stats['total_pnl']:.2f}
        - Avg P&L %: {stats['avg_pnl_percent']:.2f}%
        - Best Trade: ${stats['best_trade']:.2f}
        - Worst Trade: ${stats['worst_trade']:.2f}

        Recent Trades:
        {trades_summary}

        Provide:
        1. Overall performance assessment
        2. Strengths identified
        3. Weaknesses/risks
        4. 3 specific actionable recommendations
        4. Psychology/mindset notes
        Keep it structured and encouraging but honest.
        """

        return self._generate(prompt)

    def suggest_strategy(self, symbol: str, market_condition: str = "") -> str:
        if not self.is_available():
            return "❌ Gemini AI not configured. Set GEMINI_API_KEY environment variable."

        prompt = f"""
        As a trading strategist, suggest a trading approach for {symbol}.
        Market condition context: {market_condition or 'General'}

        Provide:
        1. Typical strategies for this asset class
        2. Key technical levels to watch
        3. Risk management guidelines
        4. Common pitfalls to avoid
        Keep it practical and educational.
        """

        return self._generate(prompt)

# Global analyzer instance
analyzer = GeminiAnalyzer()
