import os
import json
import logging
from typing import Any, Dict, Optional, List

import requests


class BrandTreeLLMRefiner:
    """
    Refines a preliminary brand tree using an LLM via simple HTTP calls.

    Supports:
    - OpenAI API (env: OPENAI_API_KEY, OPENAI_MODEL)
    - Azure OpenAI (env: AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_DEPLOYMENT, AZURE_OPENAI_API_VERSION)

    Falls back to returning the input tree if configuration is missing or requests fail.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        self.logger = logger or logging.getLogger(__name__)

        # OpenAI config
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

        # Azure OpenAI config
        self.azure_api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")  # e.g., https://your-resource.openai.azure.com
        self.azure_deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
        self.azure_api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")

        # Safety: refuse to run if neither is configured
        self.enabled = bool(self.openai_api_key or (self.azure_api_key and self.azure_endpoint and self.azure_deployment))

    def refine_tree(self, preliminary_tree: Dict[str, Any], products: Optional[List[Dict[str, Any]]] = None,
                    instructions: Optional[str] = None, temperature: float = 0.2, timeout: int = 60) -> Dict[str, Any]:
        """
        Ask the LLM to normalize brand names, infer consistent categories, and prune noise.

        Returns the refined tree JSON. If LLM is not configured or errors occur, returns the input tree.
        """
        if not self.enabled:
            self._log_info("LLM refinement disabled or not configured; returning original tree.")
            return preliminary_tree

        system_prompt = (
            "You are a data structuring expert. Given product data and a preliminary brand tree, "
            "return a clean, strictly valid JSON hierarchy with this schema: "
            "{name: string, type: 'root'|'brand'|'category'|'product', product_count?: number, data?: object, children?: array}. "
            "Rules: (1) Normalize duplicate brand spellings; (2) Group products under sensible categories; "
            "(3) Keep brand->category->product depth; (4) Preserve counts; (5) Output JSON only."
        )

        if instructions:
            system_prompt += f" Extra instructions: {instructions}"

        user_payload = {
            "preliminary_tree": preliminary_tree,
            "sample_products": (products or [])[:200],  # cap to avoid large prompts
        }

        try:
            response_text = self._call_llm(system_prompt, user_payload, temperature=temperature, timeout=timeout)
            refined = self._extract_json(response_text)
            if isinstance(refined, dict) and refined.get("name"):
                return refined
            self._log_warning("LLM response did not contain a valid JSON tree; returning original.")
            return preliminary_tree
        except Exception as e:
            self._log_error(f"LLM refinement failed: {e}")
            return preliminary_tree

    def _call_llm(self, system_prompt: str, user_payload: Dict[str, Any], temperature: float, timeout: int) -> str:
        if self.azure_api_key and self.azure_endpoint and self.azure_deployment:
            return self._call_azure_openai(system_prompt, user_payload, temperature, timeout)
        return self._call_openai(system_prompt, user_payload, temperature, timeout)

    def _call_openai(self, system_prompt: str, user_payload: Dict[str, Any], temperature: float, timeout: int) -> str:
        if not self.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY not set")

        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
            "Content-Type": "application/json"
        }
        body = {
            "model": self.openai_model,
            "temperature": temperature,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": (
                        "Return ONLY valid JSON. Here is the input as JSON:\n" +
                        json.dumps(user_payload, ensure_ascii=False)
                    )
                }
            ]
        }
        resp = requests.post(url, headers=headers, json=body, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    def _call_azure_openai(self, system_prompt: str, user_payload: Dict[str, Any], temperature: float, timeout: int) -> str:
        url = f"{self.azure_endpoint}/openai/deployments/{self.azure_deployment}/chat/completions?api-version={self.azure_api_version}"
        headers = {
            "api-key": self.azure_api_key,
            "Content-Type": "application/json"
        }
        body = {
            "temperature": temperature,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": (
                        "Return ONLY valid JSON. Here is the input as JSON:\n" +
                        json.dumps(user_payload, ensure_ascii=False)
                    )
                }
            ]
        }
        resp = requests.post(url, headers=headers, json=body, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    def _extract_json(self, text: str) -> Any:
        text = text.strip()
        # Try direct JSON
        try:
            return json.loads(text)
        except Exception:
            pass
        # Try fenced code blocks
        if "```" in text:
            parts = text.split("```")
            for part in parts:
                candidate = part.strip()
                if candidate.startswith("json"):
                    candidate = candidate[len("json"):].strip()
                try:
                    return json.loads(candidate)
                except Exception:
                    continue
        # Fallback: naive braces extraction
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start:end + 1])
            except Exception:
                return None
        return None

    def _log_info(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    def _log_warning(self, msg: str):
        if self.logger:
            self.logger.warning(msg)

    def _log_error(self, msg: str):
        if self.logger:
            self.logger.error(msg)



