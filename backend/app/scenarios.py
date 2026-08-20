"""
The 4 seeded evaluation scenarios. Each step's "triggering policies" are
retrieved live through RetrievalService (hybrid search), not hardcoded — the
scenario definitions only supply the natural-language query that a real
operator would have typed, plus the narrative and recommended actions.
"""
from __future__ import annotations

from app.retrieval import RetrievalService

SCENARIOS = [
    {
        "id": "false-alarm-burden",
        "title": "False-alarm burden overwhelms clinicians",
        "title_ar": "عبء الإنذارات الكاذبة يُثقل الأطباء",
        "summary": "Alert volume from the forecasting model rises past what the clinical workflow can absorb, "
        "risking alarm fatigue and missed true seizures.",
        "steps": [
            {
                "what_happened": "Weekly alert volume from the cloud alerting service triples after a firmware "
                "update widens the model's forecast horizon, without a corresponding change to escalation thresholds.",
                "query": "clinical decision policy alert thresholds escalation post-market surveillance monitoring",
                "recommended_actions": [
                    "Freeze the widened forecast horizon pending a documented change-control review.",
                    "Re-tune alert thresholds against the clinical decision policy before re-enabling.",
                ],
            },
            {
                "what_happened": "Clinicians begin overriding or dismissing alerts without review, eroding the "
                "human-in-the-loop safeguard the system was certified on.",
                "query": "human oversight override mechanism clinician review accountability",
                "recommended_actions": [
                    "Audit override logs for review-before-dismiss compliance.",
                    "Escalate to the accountable clinical lead defined in the oversight policy.",
                ],
            },
            {
                "what_happened": "Post-incident review finds no post-market surveillance plan was in place to "
                "catch the drift in alert volume before it reached clinicians.",
                "query": "post-market surveillance plan monitoring real-world performance adverse events",
                "recommended_actions": [
                    "Stand up a post-market surveillance plan covering alert-volume drift, not just model accuracy.",
                    "Report the threshold-tuning gap as a corrective action to the regulator of record.",
                ],
            },
        ],
    },
    {
        "id": "silent-model-drift",
        "title": "Silent model drift in a continuously-learning model",
        "title_ar": "انحراف صامت في نموذج يتعلم باستمرار",
        "summary": "The patient-specific model updates continuously; without change-control or drift monitoring, "
        "degradation is invisible until an adverse event.",
        "steps": [
            {
                "what_happened": "The multidien forecasting model incorporates new patient data weekly, drifting "
                "away from its originally validated calibration without triggering any review.",
                "query": "continuous learning model drift monitoring calibration reported",
                "recommended_actions": [
                    "Require calibration re-reporting on every scheduled model update.",
                    "Define drift thresholds that trigger mandatory human review.",
                ],
            },
            {
                "what_happened": "No change notification was filed with the regulator for the accumulated drift, "
                "because the major/minor change taxonomy does not map cleanly onto continuous learning.",
                "query": "change notification major minor change continuous learning device",
                "recommended_actions": [
                    "Document a change-control pathway explicitly designed for continuously-learning models.",
                    "File a retrospective change notification and propose a periodic reporting cadence.",
                ],
            },
            {
                "what_happened": "Sandbox validation exists for major releases but was never applied to the "
                "incremental weekly updates that produced the drift.",
                "query": "sandbox validation model updates before production rollout",
                "recommended_actions": [
                    "Extend sandbox validation to incremental updates, not only major releases.",
                    "Add automated calibration regression tests to the deployment pipeline.",
                ],
            },
        ],
    },
    {
        "id": "equity-failure-pigmentation",
        "title": "Equity failure across skin pigmentation",
        "title_ar": "فشل الإنصاف عبر درجات تصبغ الجلد",
        "summary": "PPG-based sensing is known to vary in accuracy across skin pigmentation; without subgroup "
        "reporting this failure mode is invisible in aggregate metrics.",
        "steps": [
            {
                "what_happened": "Aggregate model performance looks acceptable, but no subgroup breakdown by "
                "skin pigmentation was ever computed or reported.",
                "query": "fairness subgroup performance reported skin pigmentation equity",
                "recommended_actions": [
                    "Compute and report subgroup performance stratified by Fitzpatrick skin type.",
                    "Treat missing subgroup reporting as a release blocker for PPG-based sensors.",
                ],
            },
            {
                "what_happened": "A cluster of missed alerts is later traced to lower PPG signal quality in "
                "patients with higher skin pigmentation, a known sensor limitation that was never assessed.",
                "query": "representative datasets intended patient population generalised",
                "recommended_actions": [
                    "Audit missed-alert cases for correlation with skin pigmentation.",
                    "Require representative training data covering the full range of skin tones.",
                ],
            },
            {
                "what_happened": "WHO equity guidance on evaluating performance differences across deployment "
                "populations was not operationalised into the fairness assessment process.",
                "query": "equitable use performance differs across populations deployed",
                "recommended_actions": [
                    "Adopt the WHO equity checklist into the fairness assessment SOP.",
                    "Publish subgroup performance alongside aggregate performance for every release.",
                ],
            },
        ],
    },
    {
        "id": "scope-creep-detection-to-forecasting",
        "title": "Scope creep: detection clearance, forecasting claim",
        "title_ar": "زحف النطاق: تصريح للكشف، ادعاء بالتنبؤ",
        "summary": "The device is cleared for seizure detection but marketed as forecasting — a labelling and "
        "clinical-evaluation divergence with direct patient-safety consequences.",
        "steps": [
            {
                "what_happened": "Marketing materials describe the system as predicting seizures before onset, "
                "while the regulatory clearance covers detection of seizures already in progress.",
                "query": "labelling promotional material claims exceeding authorised indication",
                "recommended_actions": [
                    "Halt forecasting claims in all patient- and clinician-facing material immediately.",
                    "Align marketed claims to the cleared indication pending a forecasting-specific clearance.",
                ],
            },
            {
                "what_happened": "Clinical evaluation on file supports detection-grade performance; no "
                "calibration or lead-time analysis exists to substantiate a forecasting claim.",
                "query": "clinical evaluation performs as intended declared indication risk classification",
                "recommended_actions": [
                    "Commission a forecasting-specific clinical evaluation with calibration and lead-time metrics.",
                    "Do not resume forecasting claims until that evaluation is complete and cleared.",
                ],
            },
            {
                "what_happened": "Because the model is patient-specific and continuously learning, forecasting "
                "performance could quietly diverge further from what any future evaluation certifies.",
                "query": "human ai team performance evaluation model isolation",
                "recommended_actions": [
                    "Evaluate the human-AI team, not just the model, before any forecasting claim is reinstated.",
                    "Bind the forecasting clearance to the specific model version and re-validate on every update.",
                ],
            },
        ],
    },
]


def get_scenarios(workspace_id: str, retrieval: RetrievalService) -> list[dict]:
    out = []
    for scenario in SCENARIOS:
        steps_out = []
        for step in scenario["steps"]:
            hits = retrieval.search_hybrid(workspace_id, step["query"], top_k=3)
            citations = [
                {
                    "chunk_id": h.payload.get("chunk_id"),
                    "document_id": h.payload.get("document_id"),
                    "document_title": h.payload.get("document_title"),
                    "authority": h.payload.get("authority"),
                    "section": h.payload.get("section"),
                    "page": h.payload.get("page"),
                    "bbox": h.payload.get("bbox"),
                    "quoted_text": h.payload.get("quoted_text"),
                    "language": h.payload.get("language"),
                    "score": round(h.rerank_score, 4),
                }
                for h in hits
            ]
            steps_out.append(
                {
                    "what_happened": step["what_happened"],
                    "triggering_policies": citations,
                    "recommended_actions": step["recommended_actions"],
                }
            )
        out.append(
            {
                "id": scenario["id"],
                "title": scenario["title"],
                "title_ar": scenario["title_ar"],
                "summary": scenario["summary"],
                "steps": steps_out,
            }
        )
    return out
