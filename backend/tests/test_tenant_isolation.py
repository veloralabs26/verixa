"""
Adversarial tenant-isolation test: plant a point belonging to a foreign
workspace, engineered to be the nearest possible neighbour for a query fired
against the legitimate workspace, and assert RetrievalService's mandatory
workspace_id filter excludes it from every result — for both the free-text
hybrid search endpoint and the structured dimension/node lookup used by the
assessment engine.
"""
from app.state import retrieval_service
from app.seed.corpus import DOCUMENTS

# Derived, not hardcoded: the corpus grows, and a literal count here would
# make this isolation test fail for a reason that has nothing to do with
# isolation.
EXPECTED_VICTIM_CHUNKS = sum(len(d["provisions"]) for d in DOCUMENTS)

INTRUDER_WORKSPACE = "intruder-workspace"
VICTIM_WORKSPACE = "ksa-health"
MARKER_TEXT = "INTRUDER-MARKER-DO-NOT-LEAK fairness subgroup skin pigmentation equity"


def _plant_intruder_vector(query_text: str):
    # Use the *exact* query embedding so this point is the closest possible
    # dense neighbour — the strongest adversarial case for the filter.
    dense_vec = retrieval_service.embedder.embed_query(query_text)
    retrieval_service.upsert_raw_point(
        point_id="00000000-0000-0000-0000-00000000baad",
        dense_vector=dense_vec,
        payload={
            "workspace_id": INTRUDER_WORKSPACE,
            "document_id": "intruder-doc",
            "document_title": "Intruder Document",
            "authority": "INTRUDER",
            "doc_type": "Regulation",
            "section": "Planted section",
            "page": 1,
            "bbox": [0, 0, 1, 1],
            "char_span": [0, 1],
            "quoted_text": MARKER_TEXT,
            "language": "en",
            "dimensions": ["ai-inclusion"],
            "nodes": ["M"],
            "order": 0,
            "chunk_id": "intruder-chunk",
        },
    )


def test_planted_foreign_vector_never_returned_in_hybrid_search(client):
    query = "fairness subgroup performance skin pigmentation equity"
    _plant_intruder_vector(query)

    # Sanity check: the intruder point is retrievable from ITS OWN workspace,
    # proving the plant worked and isn't just silently absent from the index.
    own_hits = retrieval_service.search_hybrid(INTRUDER_WORKSPACE, query, top_k=5)
    assert any(h.payload.get("chunk_id") == "intruder-chunk" for h in own_hits)

    # The actual assertion: querying the victim workspace must NEVER surface
    # the intruder's chunk, even though it is the closest possible vector.
    victim_hits = retrieval_service.search_hybrid(VICTIM_WORKSPACE, query, top_k=10)
    assert all(h.payload.get("workspace_id") == VICTIM_WORKSPACE for h in victim_hits)
    assert all(h.payload.get("chunk_id") != "intruder-chunk" for h in victim_hits)
    assert all(MARKER_TEXT not in (h.payload.get("quoted_text") or "") for h in victim_hits)


def test_planted_foreign_vector_never_returned_via_http_search(client):
    query = "fairness subgroup performance skin pigmentation equity"
    _plant_intruder_vector(query)

    r = client.post(f"/api/workspaces/{VICTIM_WORKSPACE}/corpus/search", json={"query": query, "top_k": 10})
    assert r.status_code == 200
    results = r.json()["results"]
    assert all(res["document_id"] != "intruder-doc" for res in results)
    assert all(MARKER_TEXT not in (res["quoted_text"] or "") for res in results)


def test_planted_foreign_vector_never_returned_via_structured_lookup(client):
    query = "structured lookup isolation probe"
    _plant_intruder_vector(query)

    hits = retrieval_service.search_by_dimension_node(VICTIM_WORKSPACE, "ai-inclusion", "M", top_k=20)
    assert all(h.payload.get("workspace_id") == VICTIM_WORKSPACE for h in hits)
    assert all(h.payload.get("chunk_id") != "intruder-chunk" for h in hits)


def test_workspace_count_excludes_intruder(client):
    _plant_intruder_vector("count isolation probe")
    victim_count = retrieval_service.count(VICTIM_WORKSPACE)
    intruder_count = retrieval_service.count(INTRUDER_WORKSPACE)
    assert intruder_count >= 1
    total_after = retrieval_service._client.count(collection_name="chunks").count
    assert victim_count + intruder_count <= total_after
    assert victim_count == EXPECTED_VICTIM_CHUNKS  # unaffected by the plant
