"""TDD for deep-research MCP param passthrough + hooks (Phase 1/3).

Exercises RAG + Firecrawl hook surfaces on both success and missing-API-key paths
without network or real provider credentials (mirrors test_deep_research_mcp.py).
"""

import asyncio
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

_mcp_dir = str((Path(__file__).parent.parent / "mcp-servers" / "deep-research").resolve())
if _mcp_dir not in sys.path:
    sys.path.insert(0, _mcp_dir)

from deep_research_mcp import deep_research as _deep_tool  # type: ignore

deep_research = _deep_tool.fn if hasattr(_deep_tool, "fn") else _deep_tool


def _fake_completion(text: str = "Hook test report body.") -> MagicMock:
    comp = MagicMock()
    comp.choices = [MagicMock(message=MagicMock(content=text))]
    comp.citations = []
    comp.search_results = []
    comp.usage = None
    return comp


def test_params_default_and_passthrough_no_break():
    async def _run():
        with patch("deep_research_mcp._get_client") as mock_get:
            client = MagicMock()
            client.chat.completions.create.return_value = _fake_completion()
            mock_get.return_value = (client, "stub-model")

            res_default = await deep_research("test query for hooks")
            assert isinstance(res_default, dict)
            assert "rag_context" in res_default
            assert res_default.get("error") in (None, "")
            assert "report" in res_default

            res_hooks = await deep_research(
                "test with memory and firecrawl",
                provider="grok",
                use_memory=True,
                firecrawl_enabled=True,
            )
            assert "rag_context" in res_hooks
            assert "firecrawl" in res_hooks
            rag = res_hooks.get("rag_context", {})
            srcs = rag.get("sources", [])
            assert rag.get("enabled") is True
            assert any("context-forge" in str(s).lower() for s in srcs) or rag.get(
                "context_forge_compressed"
            ), f"context-forge path expected in rag_context; got {rag}"

        with patch("deep_research_mcp._get_client", side_effect=ValueError("missing API key")):
            res_err = await deep_research(
                "missing key path",
                use_memory=True,
                firecrawl_enabled=True,
            )
            assert "error" in res_err
            assert "rag_context" in res_err
            assert "firecrawl" in res_err
            assert res_err["rag_context"].get("enabled") is True

    asyncio.run(_run())