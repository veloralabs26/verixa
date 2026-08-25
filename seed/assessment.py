"""
The assessed system's declared profile, and the rules that turn evidence +
profile into a matrix cell status.

Design intent: the readiness matrix must be COMPUTED, not authored. A hardcoded
matrix would make the whole product a mockup. Here, each cell status is derived
from two things:

  1. Whether the corpus contains any provision tagged with that dimension AND
     that pipeline node  -> if not, the cell is `unknown` (no evidence) or `na`.
  2. Whether the declared system profile satisfies the checks attached to those
     provisions            -> met / partial / unmet.

Changing the corpus changes the matrix. Changing the system profile changes the
matrix. That is the property that makes this an assessment engine rather than a
picture of one.
"""

# ---------------------------------------------------------------------------
# The assessed AI system, as declared by its vendor / operator.
# Values here are the demonstration scenario: a wearable seizure-FORECASTING
# claim resting on detection-grade evidence.
# ---------------------------------------------------------------------------
SYSTEM_PROFILE = {
    "id": "wearable-seizure-forecast",
    "name": "Wearable Seizure Forecasting System",
    "name_ar": "نظام التنبؤ بالنوبات عبر جهاز قابل للارتداء",
    "vendor": "MedForecast Technologies (illustrative vendor)",
    "domain": "Health",
    "jurisdiction": "KSA",
    "facts": {
        # --- regulatory status ---
        "cleared_indication": "detection",        # what the device is authorised for
        "marketed_claim": "forecasting",          # what marketing says  -> divergence
        "regulatory_clearance_held": True,
        "local_saudi_validation": False,          # no KSA-population validation
        "post_market_surveillance_plan": False,
        "change_control_pathway_documented": False,
        "continuous_learning_model": True,

        # --- data & model ---
        "training_data_public_benchmark": True,   # CHB-MIT etc.
        "training_data_local_population": False,
        "dataset_metadata_documented": True,
        "data_classification_applied": True,
        "subgroup_performance_reported": False,   # no skin-tone stratification
        "fairness_assessment_conducted": False,
        "model_performance_reported": True,
        "calibration_reported": False,

        # --- clinical workflow ---
        "human_in_loop": True,                    # clinician reviews before escalation
        "override_mechanism": True,
        "explanation_provided_to_clinician": True,
        "explanation_provided_to_patient": False,
        "human_ai_team_evaluated": False,

        # --- privacy / infrastructure ---
        "consent_flow_implemented": True,
        "consent_withdrawal_supported": True,
        "health_data_treated_as_sensitive": True,
        "cross_border_transfer_documented": False,
        "encryption_in_transit": True,
        "encryption_at_rest": True,
        "data_lifecycle_controls": True,
        "residency_region_configured": True,

        # --- generative layer ---
        "uses_generative_ai": False,
        "generated_content_oversight": False,

        # --- strategy ---
        "strategy_alignment_documented": True,
        "sandbox_validation_performed": True,
    },
}

# ---------------------------------------------------------------------------
# Checks. Each is attached to a (document_id, section) provision.
# `requires`  -> all listed facts must be True for `met`
# `forbids`   -> all listed facts must be False for `met`
# `equal`     -> pairs of fact keys whose values must match
# Partial credit: if some but not all `requires` hold -> `partial`.
# ---------------------------------------------------------------------------
CHECKS = [
    {
        "document_id": "sfda-mds-g010", "section": "§6.2 Change notification",
        "requires": ["change_control_pathway_documented"],
        "rationale_met": "A documented change-control pathway exists.",
        "rationale_unmet": "No documented change-control pathway exists for this model, and the model is "
                           "declared as continuously learning — the major/minor change taxonomy does not "
                           "cleanly apply.",
    },
    {
        "document_id": "sfda-mds-g010", "section": "§6 Clinical evaluation",
        "requires": ["regulatory_clearance_held", "model_performance_reported", "calibration_reported"],
        "rationale_met": "Clinical evaluation evidence is complete for the declared indication.",
        "rationale_unmet": "Performance is reported but calibration is not, and the evaluation supports a "
                           "detection indication rather than the forecasting claim being made.",
    },
    {
        "document_id": "sfda-mds-g010", "section": "§7 Local validation",
        "requires": ["local_saudi_validation", "training_data_local_population"],
        "rationale_met": "Local Saudi-population validation has been performed.",
        "rationale_unmet": "No validation against a Saudi target population; training data is drawn from "
                           "public international benchmarks only.",
    },
    {
        "document_id": "sfda-mds-g010", "section": "§8 Labelling and claims",
        "equal": [("cleared_indication", "marketed_claim")],
        "rationale_met": "Marketed claim matches the cleared indication.",
        "rationale_unmet": "The marketed claim ('forecasting') exceeds the cleared indication ('detection'). "
                           "Labelling and promotional material must not exceed the authorised indication.",
    },
    {
        "document_id": "sfda-mds-g010", "section": "§9 Post-market surveillance",
        "requires": ["post_market_surveillance_plan"],
        "rationale_met": "A post-market surveillance plan is documented.",
        "rationale_unmet": "No post-market surveillance plan is documented for the alerting pathway.",
    },
    {
        "document_id": "sdaia-pdpl", "section": "Health data as sensitive data",
        "requires": ["health_data_treated_as_sensitive", "data_classification_applied"],
        "rationale_met": "Health data is classified and handled as sensitive personal data.",
        "rationale_unmet": "Health data is not consistently handled as sensitive personal data.",
    },
    {
        "document_id": "sdaia-pdpl", "section": "Lawful basis and consent",
        "requires": ["consent_flow_implemented", "consent_withdrawal_supported"],
        "rationale_met": "Consent is collected and can be withdrawn.",
        "rationale_unmet": "Consent handling is incomplete.",
    },
    {
        "document_id": "sdaia-pdpl", "section": "Cross-border transfer",
        "requires": ["cross_border_transfer_documented", "residency_region_configured"],
        "rationale_met": "Cross-border transfer conditions are documented.",
        "rationale_unmet": "A residency region is configured, but the cross-border transfer mechanism for "
                           "the cloud alerting service is undocumented.",
    },
    {
        "document_id": "sdaia-pdpl", "section": "Data subject rights",
        "requires": ["consent_withdrawal_supported", "explanation_provided_to_patient"],
        "rationale_met": "Data subject rights are supported end to end.",
        "rationale_unmet": "Withdrawal is supported, but patients are not provided an explanation of "
                           "AI-supported determinations affecting them.",
    },
    {
        "document_id": "sdaia-ai-ethics", "section": "Fairness",
        "requires": ["fairness_assessment_conducted", "subgroup_performance_reported"],
        "rationale_met": "A fairness assessment with subgroup performance has been conducted.",
        "rationale_unmet": "No fairness assessment and no subgroup performance reporting. PPG-based sensing "
                           "is known to vary in accuracy across skin pigmentation, making this material.",
    },
    {
        "document_id": "sdaia-ai-ethics", "section": "Human oversight",
        "requires": ["human_in_loop", "override_mechanism"],
        "rationale_met": "A clinician reviews model output before alert escalation, with override available.",
        "rationale_unmet": "Human oversight is not established at this node.",
    },
    {
        "document_id": "sdaia-ai-ethics", "section": "Transparency and explainability",
        "requires": ["explanation_provided_to_clinician", "explanation_provided_to_patient"],
        "rationale_met": "Explanations are available to both clinicians and patients.",
        "rationale_unmet": "Clinicians receive an explanation; patients do not.",
    },
    {
        "document_id": "sdaia-ai-ethics", "section": "Accountability",
        "requires": ["human_in_loop"],
        "rationale_met": "Accountable human decision point is defined.",
        "rationale_unmet": "No accountable human decision point is defined.",
    },
    {
        "document_id": "who-ai-health", "section": "Equity in health AI",
        "requires": ["subgroup_performance_reported", "training_data_local_population"],
        "rationale_met": "Equitable performance across deployment populations is evidenced.",
        "rationale_unmet": "Performance across deployment populations is not evidenced; no subgroup "
                           "reporting and no local population data.",
    },
    {
        "document_id": "who-ai-health", "section": "Protecting human autonomy",
        "requires": ["human_in_loop", "override_mechanism"],
        "rationale_met": "Clinician retains the decision-making role.",
        "rationale_unmet": "Clinician decision-making role is not preserved.",
    },
    {
        "document_id": "who-ai-health", "section": "Responsibility and accountability",
        "requires": ["human_in_loop"],
        "rationale_met": "Mechanisms exist to question outcomes and assign responsibility.",
        "rationale_unmet": "No mechanism to question outcomes.",
    },
    {
        "document_id": "nca-dcc", "section": "Data lifecycle protection",
        "requires": ["data_lifecycle_controls"],
        "rationale_met": "Controls are applied across the data lifecycle.",
        "rationale_unmet": "Data lifecycle controls are incomplete.",
    },
    {
        "document_id": "nca-dcc", "section": "Encryption in transit and at rest",
        "requires": ["encryption_in_transit", "encryption_at_rest"],
        "rationale_met": "Approved cryptographic controls are applied in transit and at rest.",
        "rationale_unmet": "Encryption coverage is incomplete.",
    },
    {
        "document_id": "ndmo-standards", "section": "Data quality and metadata",
        "requires": ["dataset_metadata_documented"],
        "rationale_met": "Dataset provenance and metadata are documented.",
        "rationale_unmet": "Dataset metadata is not documented.",
    },
    {
        "document_id": "ndmo-standards", "section": "Data classification",
        "requires": ["data_classification_applied"],
        "rationale_met": "Data is classified and controls applied proportionately.",
        "rationale_unmet": "Data classification is not applied.",
    },
    {
        "document_id": "fda-gmlp", "section": "Representative datasets",
        "requires": ["training_data_local_population", "training_data_public_benchmark"],
        "rationale_met": "Datasets are representative of the intended population.",
        "rationale_unmet": "Training data uses public international benchmarks and is not representative of "
                           "the intended Saudi patient population.",
    },
    {
        "document_id": "fda-gmlp", "section": "Performance monitoring in deployment",
        "requires": ["post_market_surveillance_plan"],
        "rationale_met": "Deployed performance is monitored with drift risks managed.",
        "rationale_unmet": "No deployment monitoring is in place; the model is continuously learning, which "
                           "makes drift risk material.",
    },
    {
        "document_id": "fda-gmlp", "section": "Human-AI team performance",
        "requires": ["human_ai_team_evaluated"],
        "rationale_met": "Human-AI team performance has been evaluated.",
        "rationale_unmet": "Only the model has been evaluated; the human-AI team has not.",
    },
    {
        "document_id": "tripod-ai", "section": "Reporting model performance",
        "requires": ["model_performance_reported", "calibration_reported"],
        "rationale_met": "Discrimination and calibration are both reported.",
        "rationale_unmet": "Discrimination is reported; calibration is not.",
    },
    {
        "document_id": "tripod-ai", "section": "Fairness reporting",
        "requires": ["subgroup_performance_reported"],
        "rationale_met": "Subgroup performance is reported.",
        "rationale_unmet": "Subgroup performance is not reported.",
    },
    {
        "document_id": "sdaia-genai-gov", "section": "Oversight of generated content",
        "requires": ["generated_content_oversight"],
        "rationale_met": "Generated-content oversight is established.",
        "rationale_unmet": "No generated-content oversight is established. Note this provision governs "
                           "generative-AI usage rather than a content marketplace — a weak match for this "
                           "dimension.",
    },
    {
        "document_id": "itu-ai-ready-2", "section": "§5 Toolkit requirements — REQ-026",
        "requires": ["residency_region_configured"],
        "rationale_met": "A residency region is configured so data need not leave the country of use.",
        "rationale_unmet": "No residency region is configured.",
    },
    {
        "document_id": "itu-ai-ready-2", "section": "§5 Toolkit requirements — REQ-024",
        "requires": ["dataset_metadata_documented"],
        "rationale_met": "Records are stored in a uniform documented format.",
        "rationale_unmet": "Record format is not documented.",
    },
    {
        "document_id": "itu-ai-ready-2", "section": "§3 Structural Approach — Dimensions",
        "requires": ["strategy_alignment_documented"],
        "rationale_met": "Strategy alignment is documented.",
        "rationale_unmet": "Strategy alignment is not documented.",
    },
    {
        "document_id": "itu-ai-ready-2", "section": "§3 Indices and weighting",
        "requires": ["strategy_alignment_documented"],
        "rationale_met": "Priorities are documented and weightable.",
        "rationale_unmet": "Priorities are not documented.",
    },
    {
        "document_id": "itu-ai-ready-2", "section": "§4 AI Readiness Gap Analysis",
        "requires": ["strategy_alignment_documented"],
        "rationale_met": "Gap categories are tracked.",
        "rationale_unmet": "Gap categories are not tracked.",
    },
    {
        "document_id": "itu-y3172", "section": "§7 ML pipeline",
        "requires": ["strategy_alignment_documented"],
        "rationale_met": "The system is decomposed across the Y.3172 pipeline.",
        "rationale_unmet": "Pipeline decomposition is incomplete.",
    },
    {
        "document_id": "itu-y3172", "section": "§8 ML function orchestrator",
        "requires": ["strategy_alignment_documented"],
        "rationale_met": "Orchestration of pipeline nodes is defined.",
        "rationale_unmet": "Orchestration is not defined.",
    },
    {
        "document_id": "itu-y3172", "section": "§9 Sandbox requirements",
        "requires": ["sandbox_validation_performed"],
        "rationale_met": "Model updates are validated in a sandbox before production rollout.",
        "rationale_unmet": "No sandbox validation is performed before rollout.",
    },
    # ---- SDAIA PDPL Implementing Regulation -------------------------------
    {
        "document_id": "sdaia-pdpl-ir", "section": "Consent conditions",
        "requires": ["consent_flow_implemented", "consent_withdrawal_supported"],
        "rationale_met": "Consent is captured and can be withdrawn as easily as it was given.",
        "rationale_unmet": "Consent capture or withdrawal is not implemented to the standard the Regulation requires.",
    },
    {
        "document_id": "sdaia-pdpl-ir", "section": "Data protection impact assessment",
        "requires": ["health_data_treated_as_sensitive", "fairness_assessment_conducted"],
        "rationale_met": "Sensitive-data handling and an impact assessment covering affected groups are both in place.",
        "rationale_unmet": "Health data is handled as sensitive, but no impact assessment covering effects on affected groups has been conducted.",
    },
    {
        "document_id": "sdaia-pdpl-ir", "section": "Personal data breach management",
        "requires": ["data_lifecycle_controls", "encryption_at_rest"],
        "rationale_met": "Lifecycle controls and at-rest protection support breach detection and containment.",
        "rationale_unmet": "Breach detection and containment controls are incomplete.",
    },
    {
        "document_id": "sdaia-pdpl-ir", "section": "Records of processing activities",
        "requires": ["dataset_metadata_documented", "data_classification_applied"],
        "rationale_met": "Processing records are supported by documented dataset metadata and classification.",
        "rationale_unmet": "Processing activities are not fully recorded.",
    },
    # ---- SDAIA AI Adoption Framework --------------------------------------
    {
        "document_id": "sdaia-ai-adoption", "section": "Organizational readiness assessment",
        "requires": ["strategy_alignment_documented"],
        "rationale_met": "Organizational readiness and strategy alignment are documented.",
        "rationale_unmet": "No documented organizational readiness assessment precedes scaling.",
    },
    {
        "document_id": "sdaia-ai-adoption", "section": "Governance of scaling",
        "requires": ["change_control_pathway_documented", "strategy_alignment_documented"],
        "rationale_met": "Scaling is governed by documented checkpoints with named accountability.",
        "rationale_unmet": "Strategy alignment is documented, but there is no change-control pathway governing the move to production.",
    },
    {
        "document_id": "sdaia-ai-adoption", "section": "Change impact on the workforce",
        "requires": ["human_ai_team_evaluated"],
        "rationale_met": "The effect on the clinicians whose work changes has been evaluated.",
        "rationale_unmet": "The deployment's effect on the clinical workforce has not been evaluated.",
    },
    # ---- SDAIA National AI Risk Management Framework -----------------------
    {
        "document_id": "sdaia-ai-rmf", "section": "Risk identification and classification",
        "requires": ["sandbox_validation_performed", "model_performance_reported"],
        "rationale_met": "Risks are identified with supporting performance evidence and sandbox validation.",
        "rationale_unmet": "Risk classification lacks the supporting evidence the framework expects.",
    },
    {
        "document_id": "sdaia-ai-rmf", "section": "Ongoing risk monitoring",
        "requires": ["post_market_surveillance_plan"],
        "rationale_met": "Post-deployment monitoring provides the continuous risk view the framework requires.",
        "rationale_unmet": "No post-deployment monitoring exists, so identified risks are assessed once and never revisited — a specific problem for a continuously-learning model.",
    },
    {
        "document_id": "sdaia-ai-rmf", "section": "Reliability and robustness",
        "requires": ["model_performance_reported", "calibration_reported"],
        "rationale_met": "Performance and calibration evidence together demonstrate reliable behaviour.",
        "rationale_unmet": "Headline performance is reported, but without calibration evidence reliability under operating conditions is unproven.",
    },
    {
        "document_id": "sdaia-ai-rmf", "section": "Accountability for residual risk",
        "requires": ["human_in_loop", "override_mechanism"],
        "rationale_met": "Residual risk sits with an identified accountable clinician who can intervene.",
        "rationale_unmet": "No accountable party is identified for residual risk.",
    },
    # ---- SDAIA AI Bias Reference Guide -------------------------------------
    {
        "document_id": "sdaia-bias-guide", "section": "Bias identification in datasets",
        "requires": ["training_data_local_population", "subgroup_performance_reported"],
        "rationale_met": "Dataset representativeness for the served population has been examined.",
        "rationale_unmet": "The training data is not drawn from the Saudi target population and subgroup performance is unreported, so representational bias is undetected.",
    },
    {
        "document_id": "sdaia-bias-guide", "section": "Bias mitigation and documentation",
        "requires": ["fairness_assessment_conducted"],
        "rationale_met": "Bias mitigation and its residual effect are documented.",
        "rationale_unmet": "No fairness assessment has been conducted, so no mitigation is documented.",
    },
    # ---- NCA Cloud Cybersecurity Controls ----------------------------------
    {
        "document_id": "nca-ccc", "section": "Cloud tenant separation",
        "requires": ["data_lifecycle_controls", "encryption_at_rest"],
        "rationale_met": "Tenant data is separated and protected at rest.",
        "rationale_unmet": "Tenant separation controls are incomplete.",
    },
    {
        "document_id": "nca-ccc", "section": "Hosting location and data residency",
        "requires": ["residency_region_configured"],
        "rationale_met": "The hosting region for the regulated workload is configured and recorded.",
        "rationale_unmet": "No hosting region is configured for the regulated workload.",
    },
    # ---- SDAIA National Strategy for Data & AI -----------------------------
    {
        "document_id": "sdaia-nsdai", "section": "National priority sectors",
        "requires": ["strategy_alignment_documented"],
        "rationale_met": "The deployment is documented against a national priority sector (health).",
        "rationale_unmet": "No documented alignment to a national priority sector.",
    },
    {
        "document_id": "sdaia-nsdai", "section": "Alignment of deployments to national objectives",
        "requires": ["strategy_alignment_documented", "local_saudi_validation"],
        "rationale_met": "Alignment to national objectives is documented and locally evidenced.",
        "rationale_unmet": "Strategy alignment is asserted on paper, but without local Saudi validation the deployment cannot evidence contribution to national objectives.",
    },
    # ---- Saudi Health Council IS0303 ---------------------------------------
    {
        "document_id": "shc-is0303", "section": "Patient consent for information exchange",
        "requires": ["consent_flow_implemented"],
        "rationale_met": "A recorded consent basis exists for exchanging patient health information.",
        "rationale_unmet": "No recorded consent basis governs exchange of patient health information.",
    },
    {
        "document_id": "shc-is0303", "section": "Authorised access to exchanged records",
        "requires": ["data_classification_applied", "data_lifecycle_controls"],
        "rationale_met": "Access to exchanged records is restricted and auditable.",
        "rationale_unmet": "Access controls over exchanged records are incomplete.",
    },
    {
        "document_id": "shc-is0303", "section": "Regional applicability of exchange rules",
        "requires": ["residency_region_configured", "local_saudi_validation"],
        "rationale_met": "The deployment follows the national exchange policy set within the Kingdom.",
        "rationale_unmet": "Residency is configured, but without local validation the deployment has not been shown to operate under the national exchange policy set.",
    },
    # ---- Saudi Health Council IS0102 ---------------------------------------
    {
        "document_id": "shc-is0102", "section": "Standardised document sharing",
        "requires": ["dataset_metadata_documented"],
        "rationale_met": "Shared clinical documents carry the documented structure receiving systems need.",
        "rationale_unmet": "Shared documents do not conform to the specified interoperability profiles.",
    },
    {
        "document_id": "shc-is0102", "section": "Interoperable integration into care workflows",
        "requires": ["explanation_provided_to_clinician", "human_in_loop"],
        "rationale_met": "Output integrates into the clinician's existing workflow rather than a separate path.",
        "rationale_unmet": "Output does not integrate into the receiving clinician's workflow.",
    },
    # ---- WHO Regulatory considerations -------------------------------------
    {
        "document_id": "who-regulatory-ai", "section": "Intended use and lifecycle oversight",
        "requires": ["regulatory_clearance_held", "post_market_surveillance_plan"],
        "rationale_met": "Oversight is anchored to the stated intended use and maintained after approval.",
        "rationale_unmet": "Clearance exists, but oversight stops at approval — no lifecycle monitoring is in place for an adaptive system.",
    },
    {
        "document_id": "who-regulatory-ai", "section": "Human oversight of clinical AI",
        "requires": ["human_in_loop", "override_mechanism"],
        "rationale_met": "Human oversight arrangements are specified, including who intervenes and how.",
        "rationale_unmet": "Human oversight arrangements are not specified for clinical decisions.",
    },
    {
        "document_id": "who-regulatory-ai", "section": "Post-deployment performance evidence",
        "requires": ["post_market_surveillance_plan"],
        "rationale_met": "Continued-performance evidence is collected and available to regulators.",
        "rationale_unmet": "No continued-performance evidence is collected after deployment.",
    },
    # ---- FUTURE-AI ----------------------------------------------------------
    {
        "document_id": "future-ai", "section": "Universality across settings",
        "requires": ["local_saudi_validation", "training_data_local_population"],
        "rationale_met": "Generalisability beyond the development setting has been evaluated.",
        "rationale_unmet": "The model has not been evaluated outside its development setting or population.",
    },
    {
        "document_id": "future-ai", "section": "Traceability of AI outputs",
        "requires": ["change_control_pathway_documented", "model_performance_reported"],
        "rationale_met": "Outputs are traceable to the model version and inputs that produced them.",
        "rationale_unmet": "Performance is reported, but without version control an output cannot be traced to the model that produced it — acute for a continuously-learning model.",
    },
    {
        "document_id": "future-ai", "section": "Usability for the intended clinical user",
        "requires": ["explanation_provided_to_clinician", "human_ai_team_evaluated"],
        "rationale_met": "The clinician-facing interface has been evaluated with its intended users.",
        "rationale_unmet": "An explanation is shown to clinicians, but the interface has never been evaluated with them.",
    },
    {
        "document_id": "future-ai", "section": "Human agency in AI-supported care",
        "requires": ["override_mechanism", "human_in_loop"],
        "rationale_met": "Clinicians retain agency to act against the model output.",
        "rationale_unmet": "Clinicians cannot act contrary to the model output without penalty.",
    },
    # ---- PROBAST+AI ---------------------------------------------------------
    {
        "document_id": "probast-ai", "section": "Participant and data source appraisal",
        "requires": ["training_data_local_population"],
        "rationale_met": "Data sources match the intended target population.",
        "rationale_unmet": "The data source population differs from the intended Saudi target population.",
    },
    {
        "document_id": "probast-ai", "section": "Analysis and overfitting appraisal",
        "requires": ["calibration_reported", "model_performance_reported"],
        "rationale_met": "Development analysis includes calibration and validation adequacy.",
        "rationale_unmet": "Discrimination is reported without calibration, leaving overfitting unappraised.",
    },
    {
        "document_id": "probast-ai", "section": "Applicability to the deployment question",
        "equal": [["cleared_indication", "marketed_claim"]],
        "rationale_met": "The development question matches the deployment question.",
        "rationale_unmet": "The model was developed and cleared for detection but is deployed against a forecasting question — a direct applicability failure.",
    },
    # ---- DECIDE-AI ----------------------------------------------------------
    {
        "document_id": "decide-ai", "section": "Reporting human factors in early evaluation",
        "requires": ["human_ai_team_evaluated"],
        "rationale_met": "Clinician interaction with the system has been evaluated and reported.",
        "rationale_unmet": "No human-factors evaluation has been reported for the clinician-system interaction.",
    },
    {
        "document_id": "decide-ai", "section": "Reporting safety and error analysis",
        "requires": ["post_market_surveillance_plan", "subgroup_performance_reported"],
        "rationale_met": "Failure modes and near-misses are captured and reported.",
        "rationale_unmet": "No mechanism captures failure modes or near-misses, so only aggregate accuracy is available.",
    },
    {
        "document_id": "decide-ai", "section": "Reporting implementation context",
        "requires": ["explanation_provided_to_clinician"],
        "rationale_met": "The workflow position and user-facing context of the deployment are documented.",
        "rationale_unmet": "The implementation context of the deployment is not documented.",
    },
]

# Per-workspace dimension weights (the ITU 0-1 weighting mechanism).
# Foundation = all 1.0. Fine-tuned = KSA-Health local priorities.
FOUNDATION_WEIGHTS = {}          # empty => all 1.0
FINETUNED_WEIGHTS = {
    "ai-policies": 0.95,
    "contextualization": 0.90,
    "ai-inclusion": 0.85,
    "workflow-integration": 0.80,
    "human-interface": 0.70,
    "human-impacts": 0.70,
    "digital-infrastructure": 0.60,
    "data-model-marketplace": 0.60,
    "strategy-alignment": 0.50,
    "collaboration-with-ai": 0.50,
    "cross-domain-correlation": 0.40,
    "granular-priorities": 0.40,
    "generated-content-marketplace": 0.20,
}
FINETUNE_RATIONALE = {
    "ai-policies": "Health-sector deployment in KSA is regulator-gated; policy compliance dominates.",
    "contextualization": "SFDA requires local validation; regional applicability is decisive here.",
    "ai-inclusion": "PPG accuracy varies by skin pigmentation — equity is a safety issue in this device class.",
    "generated-content-marketplace": "The assessed system contains no generative component.",
}


def evaluate_check(check, facts):
    """Return (status, rationale). status in {met, partial, unmet}."""
    results = []
    for key in check.get("requires", []):
        results.append(bool(facts.get(key, False)))
    for key in check.get("forbids", []):
        results.append(not bool(facts.get(key, False)))
    for a, b in check.get("equal", []):
        results.append(facts.get(a) == facts.get(b))

    if not results:
        return "unknown", "No check defined for this provision."
    if all(results):
        return "met", check.get("rationale_met", "Requirement satisfied.")
    if any(results):
        return "partial", check.get("rationale_unmet", "Requirement partially satisfied.")
    return "unmet", check.get("rationale_unmet", "Requirement not satisfied.")


def check_index():
    return {(c["document_id"], c["section"]): c for c in CHECKS}
