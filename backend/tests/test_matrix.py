def test_cross_domain_correlation_is_unknown_everywhere(client):
    """cross-domain-correlation has zero corpus provisions (see corpus.py) so
    every cell in that row must be 'unknown' — no evidence, not a computed
    unmet/na."""
    r = client.get("/api/workspaces/ksa-health/assessments/main")
    assert r.status_code == 200
    matrix = r.json()
    rows = {row["dimension"]["id"]: row for row in matrix["rows"]}
    row = rows["cross-domain-correlation"]
    statuses = {cell["status"] for cell in row["cells"].values()}
    assert statuses == {"unknown"}


def test_scope_creep_cell_is_unmet(client):
    """ai-policies x M must be unmet: SFDA MDS-G010 §8 requires the marketed
    claim to match the cleared indication, and SYSTEM_PROFILE declares
    cleared_indication='detection' while marketed_claim='forecasting'."""
    r = client.get("/api/workspaces/ksa-health/assessments/main")
    matrix = r.json()
    rows = {row["dimension"]["id"]: row for row in matrix["rows"]}
    cell = rows["ai-policies"]["cells"]["M"]
    assert cell["status"] == "unmet"

    labelling = [
        ra for ra in cell["rationales"]
        if ra["document_id"] == "sfda-mds-g010" and "Labelling" in ra["section"]
    ]
    assert labelling, "expected the §8 Labelling and claims rationale in this cell"
    assert labelling[0]["status"] == "unmet"
    assert "exceeds the cleared indication" in labelling[0]["rationale"]


def test_status_distribution_has_all_five_states(client):
    r = client.get("/api/workspaces/ksa-health/assessments/main")
    matrix = r.json()
    assert set(matrix["status_distribution"].keys()) == {"met", "partial", "unmet", "unknown", "na"}


def test_gaps_include_a_blocking_gap(client):
    r = client.get("/api/workspaces/ksa-health/assessments/main/gaps")
    gaps = r.json()
    assert gaps["total"] > 0
    assert gaps["by_severity_counts"]["blocking"] > 0
    blocking = [f for f in gaps["findings"] if f["severity"] == "blocking"][0]
    assert "Blocking" in blocking["severity_explanation"]
    assert blocking["citations"], "a blocking gap must carry evidence citations"


def test_evaluate_abstains_with_no_evidence_for_cross_domain(client):
    r = client.post(
        "/api/workspaces/ksa-health/assessments/main/dimensions/cross-domain-correlation/nodes/M/evaluate"
    )
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "no_evidence"
    assert "reason" in body and body["reason"]
    assert "corpus_gap_suggestion" in body


def test_evaluate_returns_finding_with_citations_for_scope_creep(client):
    r = client.post("/api/workspaces/ksa-health/assessments/main/dimensions/ai-policies/nodes/M/evaluate")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "finding"
    assert body["cell_status"] == "unmet"
    for claim in body["finding"]["claims"]:
        assert len(claim["citations"]) >= 1
