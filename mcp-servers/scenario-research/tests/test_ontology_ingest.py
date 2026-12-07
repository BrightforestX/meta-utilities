"""Contract tests for ontology ingest/delete (Weaviate recall layer).

Mocks Weaviate client so tests stay portable and do not require live vector DB.
"""

from __future__ import annotations

import sys
from types import ModuleType
from unittest.mock import MagicMock, patch

import pytest

from scenario_research.ontology_ingest import COLLECTION, _delete_by_filter, delete_ontology


def _install_fake_weaviate_filter_module():
    """Minimal Filter stub so _delete_impl can build where clauses without weaviate-client."""
    filt = MagicMock()
    filt.by_property.return_value.equal.return_value = MagicMock(name="name_eq")
    filt.by_property.return_value.like.return_value = MagicMock(name="source_like")
    query_mod = ModuleType("weaviate.classes.query")
    query_mod.Filter = filt  # type: ignore[attr-defined]
    classes_mod = ModuleType("weaviate.classes")
    classes_mod.query = query_mod  # type: ignore[attr-defined]
    root = ModuleType("weaviate")
    root.classes = classes_mod  # type: ignore[attr-defined]
    return {
        "weaviate": root,
        "weaviate.classes": classes_mod,
        "weaviate.classes.query": query_mod,
    }


def test_delete_by_filter_returns_count_and_removed_sample():
    coll = MagicMock()
    obj = MagicMock()
    obj.properties = {"name": "MemoryItem"}
    coll.query.fetch_objects.return_value = MagicMock(objects=[obj])
    delete_result = MagicMock()
    delete_result.successful = 1
    coll.data.delete_many.return_value = delete_result

    out = _delete_by_filter(coll, where=MagicMock())

    assert out["deleted"] == 1
    assert out["removed"] == ["MemoryItem"]
    coll.data.delete_many.assert_called_once()


@pytest.mark.asyncio
async def test_delete_ontology_graceful_when_weaviate_unavailable():
    with patch("scenario_research.ontology_ingest._get_weaviate_client", return_value=None):
        res = await delete_ontology(name="MemoryItem")

    assert res["ok"] is False
    assert res["weaviate_available"] is False
    assert res["deleted"] == 0
    assert res["selectors"]["name"] == "MemoryItem"
    assert res.get("collection") == COLLECTION
    assert "disk" in res["msg"].lower() or "Weaviate" in res["msg"]


@pytest.mark.asyncio
async def test_delete_ontology_requires_selector_or_delete_all():
    mock_client = MagicMock()
    with patch.dict(sys.modules, _install_fake_weaviate_filter_module()), patch(
        "scenario_research.ontology_ingest._get_weaviate_client", return_value=mock_client
    ), patch("scenario_research.ontology_ingest._ensure_weaviate_collection", return_value=True):
        res = await delete_ontology()

    assert res["ok"] is False
    assert res["deleted"] == 0
    assert "No selector" in res["msg"]
    mock_client.close.assert_called()


@pytest.mark.asyncio
async def test_delete_ontology_by_name_uses_exact_selector():
    mock_client = MagicMock()

    with patch.dict(sys.modules, _install_fake_weaviate_filter_module()), patch(
        "scenario_research.ontology_ingest._get_weaviate_client", return_value=mock_client
    ), patch("scenario_research.ontology_ingest._ensure_weaviate_collection", return_value=True), patch(
        "scenario_research.ontology_ingest._delete_by_filter",
        return_value={"deleted": 2, "removed": ["MemoryItem", "PolicyNode"]},
    ) as mock_del:
        res = await delete_ontology(name="MemoryItem")

    assert res["ok"] is True
    assert res["deleted"] == 2
    assert "MemoryItem" in res["removed"]
    assert res["selectors"]["name"] == "MemoryItem"
    mock_del.assert_called_once()
    mock_client.close.assert_called()