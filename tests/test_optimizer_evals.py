import os
import unittest
from unittest.mock import AsyncMock, Mock, patch

from fastapi import HTTPException

from app.main import OptimizeRequest, optimize_prompt, tokenizer


class OptimizerEvaluationTests(unittest.IsolatedAsyncioTestCase):
    def make_client(self, workflow_result):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = workflow_result

        client = AsyncMock()
        client.__aenter__.return_value = client
        client.post.return_value = response
        return client

    async def test_reports_token_savings_for_compressed_prompt(self):
        prompt = "Please explain machine learning in a detailed and thorough way."
        optimized = "Explain machine learning."
        client = self.make_client({
            "optimized_prompt": optimized,
            "optimization_method": "nlp_semantic",
            "status": "optimized",
            "reason": "Removed redundant wording.",
        })

        with patch.dict(os.environ, {"N8N_WEBHOOK_URL": "https://workflow.test"}):
            with patch("app.main.httpx.AsyncClient", return_value=client):
                result = await optimize_prompt(OptimizeRequest(prompt=prompt))

        original_tokens = len(tokenizer.encode(prompt))
        optimized_tokens = len(tokenizer.encode(optimized))
        self.assertEqual(result.optimized_prompt, optimized)
        self.assertEqual(result.original_tokens, original_tokens)
        self.assertEqual(result.optimized_tokens, optimized_tokens)
        self.assertEqual(result.tokens_saved, original_tokens - optimized_tokens)
        self.assertEqual(
            result.reduction_percent,
            round((original_tokens - optimized_tokens) / original_tokens * 100, 2),
        )

    async def test_preserves_original_when_optimization_does_not_save_tokens(self):
        prompt = "Explain NLP."
        client = self.make_client({
            "optimized_prompt": "Please explain natural language processing.",
            "optimization_method": "nlp_semantic",
            "status": "optimized",
            "reason": "Expanded the wording.",
        })

        with patch.dict(os.environ, {"N8N_WEBHOOK_URL": "https://workflow.test"}):
            with patch("app.main.httpx.AsyncClient", return_value=client):
                result = await optimize_prompt(OptimizeRequest(prompt=prompt))

        self.assertEqual(result.optimized_prompt, prompt)
        self.assertEqual(result.status, "unchanged")
        self.assertEqual(result.optimized_tokens, result.original_tokens)
        self.assertEqual(result.tokens_saved, 0)
        self.assertEqual(result.reduction_percent, 0.0)

    async def test_accepts_workflow_output_envelope_and_sends_shared_secret(self):
        prompt = "Describe AI in detail."
        client = self.make_client({
            "output": {
                "optimized_prompt": "Describe AI.",
                "optimization_method": "nlp_semantic",
                "status": "optimized",
                "reason": "Removed unnecessary wording.",
            }
        })

        with patch.dict(
            os.environ,
            {
                "N8N_WEBHOOK_URL": "https://workflow.test",
                "N8N_WEBHOOK_SECRET": "test-secret",
            },
        ):
            with patch("app.main.httpx.AsyncClient", return_value=client):
                result = await optimize_prompt(OptimizeRequest(prompt=prompt))

        self.assertEqual(result.optimized_prompt, "Describe AI.")
        client.post.assert_awaited_once_with(
            "https://workflow.test",
            json={"prompt": prompt},
            headers={"X-Optimizer-Secret": "test-secret"},
        )

    async def test_rejects_invalid_workflow_result(self):
        client = self.make_client({
            "optimized_prompt": "Short version.",
            "optimization_method": "unexpected",
            "status": "optimized",
        })

        with patch.dict(os.environ, {"N8N_WEBHOOK_URL": "https://workflow.test"}):
            with patch("app.main.httpx.AsyncClient", return_value=client):
                with self.assertRaises(HTTPException) as raised:
                    await optimize_prompt(
                        OptimizeRequest(prompt="Long original prompt.")
                    )

        self.assertEqual(raised.exception.status_code, 502)

    async def test_returns_service_unavailable_when_webhook_is_not_configured(self):
        with patch.dict(os.environ, {"N8N_WEBHOOK_URL": ""}):
            with self.assertRaises(HTTPException) as raised:
                await optimize_prompt(OptimizeRequest(prompt="Explain NLP."))

        self.assertEqual(raised.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main()
