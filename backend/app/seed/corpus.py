"""
VERIXA demo knowledge-base corpus.

HONESTY NOTE — read this before using anything here in a submission:

Each entry below describes a REAL, publicly published document (correct authority,
title, and publisher). The `provisions` text is a PARAPHRASED SUMMARY of the
provision, written for the demo corpus — it is NOT a verbatim quotation from the
source PDF, except where `verbatim=True` is set.

Why this matters: VERIXA's whole thesis is citation traceability. Shipping
fabricated "verbatim" regulatory quotes would contradict that. So the demo corpus
is explicitly labelled as an excerpt compilation, the UI shows that label, and the
production path is to drop the real PDF into the same ingestion pipeline — which
parses it, extracts real bounding boxes, and produces real verbatim citations with
no code change.

The pipeline that indexes these documents is real. The bounding boxes extracted
from the generated PDFs are real. Only the excerpt wording is a stand-in.
"""

# ---------------------------------------------------------------------------
# Y.3172 pipeline nodes the demo system decomposes into
# ---------------------------------------------------------------------------
PIPELINE_NODES = [
    ("SRC",  "Source of data",   "مصدر البيانات",
     "EEG / PPG / EDA wearable sensors, patient-worn",
     "مستشعرات EEG / PPG / EDA قابلة للارتداء"),
    ("C",    "Collector",        "جامع البيانات",
     "Companion phone application with edge buffer",
     "تطبيق الهاتف المرافق مع ذاكرة مؤقتة طرفية"),
    ("PP",   "Preprocessor",     "المعالج المسبق",
     "Artifact rejection and signal filtering",
     "إزالة التشويش وتصفية الإشارة"),
    ("M",    "Model",            "النموذج",
     "Patient-specific multidien + PPG forecasting model",
     "نموذج تنبؤ خاص بالمريض متعدد الدورات"),
    ("P",    "Policy",           "السياسة",
     "Clinical decision policy — alert thresholds and escalation",
     "سياسة القرار السريري — عتبات التنبيه والتصعيد"),
    ("D",    "Distributor",      "الموزّع",
     "Cloud alerting service and caregiver push notifications",
     "خدمة التنبيه السحابية وإشعارات مقدمي الرعاية"),
    ("SINK", "Inference target", "هدف الاستدلال",
     "Patient / caregiver mobile application",
     "تطبيق المريض / مقدم الرعاية"),
]

# ---------------------------------------------------------------------------
# The 13 ITU AI Ready 2.0 dimensions (canonical names, verbatim from Report 2.0)
# ---------------------------------------------------------------------------
DIMENSIONS = [
    ("data-model-marketplace",       "Data/Model Marketplace",
     "سوق البيانات والنماذج", "Open data, open source"),
    ("generated-content-marketplace", "Generated Content Marketplace",
     "سوق المحتوى المُولَّد", "Open data, open source"),
    ("cross-domain-correlation",      "Cross-domain Correlation Analysis",
     "تحليل الارتباط بين المجالات", "Open data, standards"),
    ("contextualization",             "Contextualization and Regional Impact",
     "السياق والأثر الإقليمي", "Open data, research, deployment"),
    ("workflow-integration",          "Level of Integration of AI in Workflows",
     "مستوى دمج الذكاء الاصطناعي في سير العمل", "Standards"),
    ("human-interface",               "Human Interface",
     "واجهة الإنسان", "Standards, deployment"),
    ("strategy-alignment",            "Strategy Alignment",
     "مواءمة الاستراتيجية", "Standards"),
    ("collaboration-with-ai",         "Collaboration with AI",
     "التعاون مع الذكاء الاصطناعي", "Open source, standards"),
    ("human-impacts",                 "Impacts of Humans in AI Integration",
     "أثر الإنسان في دمج الذكاء الاصطناعي", "Sandbox"),
    ("ai-policies",                   "AI & Policies",
     "الذكاء الاصطناعي والسياسات", "Sandbox, deployment"),
    ("ai-inclusion",                  "AI for Inclusion",
     "الذكاء الاصطناعي من أجل الشمول", "Sandbox"),
    ("granular-priorities",           "Granular Priorities",
     "الأولويات التفصيلية", "Deployment"),
    ("digital-infrastructure",        "Digital Infrastructure",
     "البنية التحتية الرقمية", "Deployment"),
]

FACTORS = ["Data", "Research", "Deployment Support", "Standards",
           "Open Source and Code", "Sandbox Environments"]

# ---------------------------------------------------------------------------
# Corpus. Each provision becomes an indexed, citable chunk.
# `dims` = ITU dimensions the provision provides evidence for
# `nodes` = Y.3172 nodes it governs
# ---------------------------------------------------------------------------
DOCUMENTS = [
    {
        "id": "itu-ai-ready-2",
        "authority": "ITU",
        "title": "AI Ready — Analysis Towards a Standardized Readiness Framework, Report 2.0",
        "title_ar": "الجاهزية للذكاء الاصطناعي — نحو إطار موحّد لتقييم الجاهزية، التقرير 2.0",
        "publisher": "ITU AI for Good",
        "year": 2025,
        "language": "en",
        "url": "https://www.itu.int/hub/publication/t-ai4g-ai4good-2025-6/",
        "doc_type": "Framework",
        "provisions": [
            ("§3 Structural Approach — Dimensions",
             "The framework identifies thirteen readiness dimensions, each mapped to one or more of six "
             "fundamental factors: Data, Research, Deployment Support, Standards, Open Source and Code, "
             "and Sandbox Environments. Dimensions are assessed individually rather than as a single "
             "aggregate score.",
             ["strategy-alignment"], ["M"]),
            ("§3 Indices and weighting",
             "Two index types apply to both dimensions and metrics: a binary zero-or-one filter indicating "
             "whether a capability is present, and a weighting between zero and one reflecting the relative "
             "importance assigned to that dimension or metric in a given country or organisation.",
             ["strategy-alignment", "granular-priorities"], ["M"]),
            ("§4 AI Readiness Gap Analysis",
             "Gap analysis distinguishes three categories: standards gaps, where no standard exists to "
             "govern a capability; implementation gaps, where infrastructure or capability is missing to "
             "execute what policy requires; and policy gaps, where a jurisdiction has no policy or holds "
             "conflicting policies.",
             ["ai-policies"], ["P"]),
            ("§5 Toolkit requirements — REQ-024",
             "The knowledge base uses a uniform standardised record format for the storage and processing "
             "of knowledge records, where knowledge records are a processed form of data inputs.",
             ["data-model-marketplace"], ["PP"]),
            ("§5 Toolkit requirements — REQ-026",
             "The toolkit is intended to be used locally, with data not moved from the country of use.",
             ["digital-infrastructure", "contextualization"], ["D"]),
        ],
    },
    {
        "id": "itu-y3172",
        "authority": "ITU-T",
        "title": "Recommendation Y.3172 — Architectural framework for machine learning in future networks including IMT-2020",
        "title_ar": "التوصية Y.3172 — الإطار المعماري للتعلم الآلي في الشبكات المستقبلية",
        "publisher": "ITU-T Study Group 13",
        "year": 2019,
        "language": "en",
        "url": "https://www.itu.int/rec/T-REC-Y.3172-201906-I",
        "doc_type": "Standard",
        "provisions": [
            ("§7 ML pipeline",
             "The machine learning pipeline comprises a source of data, a collector, a preprocessor, a "
             "model, a policy component, a distributor, and an inference target or sink. Each node is "
             "separately addressable for management and monitoring purposes.",
             ["workflow-integration", "digital-infrastructure"], ["SRC", "C", "PP", "M", "P", "D", "SINK"]),
            ("§8 ML function orchestrator",
             "The orchestrator manages the lifecycle of pipeline nodes, including placement, chaining, and "
             "the configuration of models across the underlay network.",
             ["workflow-integration"], ["M"]),
            ("§9 Sandbox requirements",
             "A sandbox environment permits models to be trained and validated in isolation from the live "
             "network before deployment to production inference targets.",
             ["collaboration-with-ai"], ["M"]),
        ],
    },
    {
        "id": "sfda-mds-g010",
        "authority": "SFDA",
        "title": "MDS-G010 — Guidance on Artificial Intelligence and Machine Learning Technologies Based Medical Devices",
        "title_ar": "MDS-G010 — إرشادات الأجهزة الطبية القائمة على تقنيات الذكاء الاصطناعي والتعلم الآلي",
        "publisher": "Saudi Food and Drug Authority",
        "year": 2022,
        "language": "en",
        "url": "https://www.sfda.gov.sa/sites/default/files/2023-01/MDS-G010ML.pdf",
        "doc_type": "Regulation",
        "provisions": [
            ("§6.2 Change notification",
             "Manufacturers are required to notify the Authority of major changes affecting the safety or "
             "effectiveness of an AI/ML-based medical device within ten working days, and of minor changes "
             "within thirty days.",
             ["ai-policies", "workflow-integration"], ["M", "D"]),
            ("§6 Clinical evaluation",
             "Clinical evaluation should demonstrate that the device performs as intended for its declared "
             "indication in the target population, supported by evidence appropriate to the device's risk "
             "classification.",
             ["contextualization", "ai-policies"], ["M"]),
            ("§7 Local validation",
             "Devices developed or approved in other jurisdictions should be locally validated, with the "
             "reference dataset reflecting the characteristics of the intended Saudi target population.",
             ["contextualization", "ai-inclusion"], ["SRC", "M"]),
            ("§8 Labelling and claims",
             "Device labelling and promotional material must remain consistent with the indication for "
             "which the device has been authorised. Claims exceeding the authorised indication are not "
             "permitted.",
             ["ai-policies", "human-interface"], ["M", "SINK"]),
            ("§9 Post-market surveillance",
             "Manufacturers shall maintain a post-market surveillance plan appropriate to the device, "
             "including procedures for monitoring real-world performance and reporting adverse events.",
             ["ai-policies", "workflow-integration"], ["D", "M"]),
        ],
    },
    {
        "id": "sdaia-pdpl",
        "authority": "SDAIA",
        "title": "Personal Data Protection Law (PDPL)",
        "title_ar": "نظام حماية البيانات الشخصية",
        "publisher": "Saudi Data and AI Authority",
        "year": 2023,
        "language": "ar",
        "url": "https://sdaia.gov.sa/en/SDAIA/about/Documents/Personal%20Data%20English%20V2-23April2023-%20Reviewed-.pdf",
        "doc_type": "Law",
        "provisions": [
            ("Health data as sensitive data",
             "Health data is classified as sensitive personal data and is subject to heightened protection "
             "requirements relative to ordinary personal data.",
             ["ai-policies", "contextualization"], ["SRC", "C", "SINK"]),
            ("Lawful basis and consent",
             "Processing of personal data requires a lawful basis. Where consent is relied upon it must be "
             "freely given, specific, and capable of being withdrawn by the data subject.",
             ["ai-policies", "human-interface"], ["C", "SINK"]),
            ("Cross-border transfer",
             "Transfer of personal data outside the Kingdom is restricted and permitted only where the "
             "conditions established by the Law and its Implementing Regulation are satisfied.",
             ["digital-infrastructure", "ai-policies"], ["D"]),
            ("Data subject rights",
             "Data subjects have the right to be informed, to access their personal data, to request "
             "correction, and to request destruction of their personal data.",
             ["human-interface", "human-impacts"], ["SINK"]),
        ],
    },
    {
        "id": "sdaia-ai-ethics",
        "authority": "SDAIA",
        "title": "AI Ethics Principles — Principles and Controls",
        "title_ar": "مبادئ وضوابط أخلاقيات الذكاء الاصطناعي",
        "publisher": "Saudi Data and AI Authority",
        "year": 2023,
        "language": "en",
        "url": "https://sdaia.gov.sa/",
        "doc_type": "Guidance",
        "provisions": [
            ("Fairness",
             "AI systems should be designed and evaluated to avoid unjust discriminatory effects across "
             "population groups, including groups defined by characteristics that the system does not "
             "explicitly model.",
             ["ai-inclusion", "human-impacts"], ["M", "SRC"]),
            ("Human oversight",
             "Systems influencing consequential decisions should preserve meaningful human oversight, with "
             "a defined point at which a human reviews or can override an automated determination.",
             ["human-impacts", "collaboration-with-ai", "human-interface"], ["P"]),
            ("Transparency and explainability",
             "Those affected by an AI-supported decision should be able to obtain an explanation of the "
             "basis on which the determination was reached, proportionate to its consequences.",
             ["human-interface", "collaboration-with-ai"], ["P", "SINK"]),
            ("Accountability",
             "Responsibility for outcomes produced by an AI system remains with identified accountable "
             "parties and is not transferred to the system itself.",
             ["ai-policies", "human-impacts"], ["P"]),
        ],
    },
    {
        "id": "who-ai-health",
        "authority": "WHO",
        "title": "Ethics and governance of artificial intelligence for health",
        "title_ar": "أخلاقيات وحوكمة الذكاء الاصطناعي في مجال الصحة",
        "publisher": "World Health Organization",
        "year": 2021,
        "language": "en",
        "url": "https://www.who.int/publications/i/item/9789240029200",
        "doc_type": "Guidance",
        "provisions": [
            ("Equity in health AI",
             "AI for health should be designed to encourage the widest possible equitable use, and should "
             "be evaluated for whether performance differs across the populations in which it is deployed.",
             ["ai-inclusion", "human-impacts"], ["SRC", "M", "SINK"]),
            ("Protecting human autonomy",
             "Deployment of AI in health should preserve human autonomy, ensuring clinicians retain the "
             "decision-making role and that patients remain informed participants in their care.",
             ["human-impacts", "human-interface"], ["P", "SINK"]),
            ("Responsibility and accountability",
             "Where an AI system's use contributes to harm, mechanisms should exist for questioning the "
             "outcome and assigning responsibility.",
             ["ai-policies", "human-impacts"], ["P"]),
        ],
    },
    {
        "id": "nca-dcc",
        "authority": "NCA",
        "title": "Data Cybersecurity Controls (DCC-1:2022)",
        "title_ar": "ضوابط الأمن السيبراني للبيانات",
        "publisher": "National Cybersecurity Authority",
        "year": 2022,
        "language": "en",
        "url": "https://nca.gov.sa/",
        "doc_type": "Controls",
        "provisions": [
            ("Data lifecycle protection",
             "Cybersecurity requirements apply across the full data lifecycle, covering creation, "
             "transmission, storage, processing, sharing, and destruction of data.",
             ["digital-infrastructure", "data-model-marketplace"], ["C", "PP", "D"]),
            ("Encryption in transit and at rest",
             "Data classified above the lowest sensitivity tier must be protected by approved "
             "cryptographic controls both in transit and at rest.",
             ["digital-infrastructure"], ["C", "D"]),
        ],
    },
    {
        "id": "ndmo-standards",
        "authority": "NDMO",
        "title": "Data Management and Personal Data Protection Standards, Version 1.5",
        "title_ar": "معايير إدارة البيانات وحماية البيانات الشخصية، الإصدار 1.5",
        "publisher": "National Data Management Office",
        "year": 2022,
        "language": "en",
        "url": "https://sdaia.gov.sa/ndmo/",
        "doc_type": "Standards",
        "provisions": [
            ("Data quality and metadata",
             "Datasets used in production systems require documented quality criteria and maintained "
             "metadata describing provenance, classification, and permitted use.",
             ["data-model-marketplace", "contextualization"], ["SRC", "PP"]),
            ("Data classification",
             "Data must be classified according to sensitivity, and controls applied proportionate to the "
             "assigned classification level.",
             ["data-model-marketplace", "digital-infrastructure"], ["C", "PP"]),
        ],
    },
    {
        "id": "fda-gmlp",
        "authority": "FDA / Health Canada / MHRA",
        "title": "Good Machine Learning Practice for Medical Device Development: Guiding Principles",
        "title_ar": "الممارسات الجيدة للتعلم الآلي في تطوير الأجهزة الطبية",
        "publisher": "US FDA, Health Canada, MHRA",
        "year": 2021,
        "language": "en",
        "url": "https://www.fda.gov/media/153486/download",
        "doc_type": "Guidance",
        "provisions": [
            ("Representative datasets",
             "Clinical study participants and datasets should be representative of the intended patient "
             "population, so that results can be reasonably generalised to that population.",
             ["ai-inclusion", "data-model-marketplace"], ["SRC", "M"]),
            ("Performance monitoring in deployment",
             "Deployed models should be monitored for performance in real-world use, with retraining risks "
             "such as overfitting and dataset drift managed explicitly.",
             ["workflow-integration", "ai-policies"], ["M", "D"]),
            ("Human-AI team performance",
             "Where the model output is intended to inform a human decision, evaluation should address the "
             "performance of the human-AI team rather than the model in isolation.",
             ["collaboration-with-ai", "human-impacts"], ["P"]),
        ],
    },
    {
        # NOTE: this document is the ONLY source touching Generated Content
        # Marketplace, and it does so weakly — it governs generative-AI *usage*,
        # not a content marketplace. The assessment surfaces it as a partial /
        # weak match rather than treating the dimension as covered.
        "id": "sdaia-genai-gov",
        "authority": "SDAIA",
        "title": "Generative AI Guidelines for Government",
        "title_ar": "إرشادات الذكاء الاصطناعي التوليدي للجهات الحكومية",
        "publisher": "Saudi Data and AI Authority",
        "year": 2024,
        "language": "en",
        "url": "https://sdaia.gov.sa/",
        "doc_type": "Guidance",
        "provisions": [
            ("Oversight of generated content",
             "Government entities adopting generative AI should establish oversight of generated outputs, "
             "including review of content risks prior to publication or operational use.",
             ["generated-content-marketplace", "human-interface"], ["SINK"]),
        ],
    },
    {
        "id": "tripod-ai",
        "authority": "BMJ",
        "title": "TRIPOD+AI statement: reporting of clinical prediction models using regression or machine learning methods",
        "title_ar": "بيان TRIPOD+AI للإبلاغ عن نماذج التنبؤ السريري",
        "publisher": "The BMJ",
        "year": 2024,
        "language": "en",
        "url": "https://www.bmj.com/content/385/bmj-2023-078378",
        "doc_type": "Reporting guideline",
        "provisions": [
            ("Reporting model performance",
             "Reports of clinical prediction models should present discrimination and calibration measures, "
             "with uncertainty intervals, separately for development and any validation datasets.",
             ["data-model-marketplace", "workflow-integration"], ["M"]),
            ("Fairness reporting",
             "Reporting should describe how fairness across relevant population subgroups was assessed, "
             "and present subgroup performance where applicable.",
             ["ai-inclusion"], ["M"]),
        ],
    },
]


def all_provision_records():
    """Flatten the corpus into individual citable provision records."""
    out = []
    for doc in DOCUMENTS:
        for idx, (section, text, dims, nodes) in enumerate(doc["provisions"]):
            out.append({
                "document_id": doc["id"],
                "authority": doc["authority"],
                "document_title": doc["title"],
                "section": section,
                "text": text,
                "dimensions": dims,
                "nodes": nodes,
                "order": idx,
                "language": doc["language"],
            })
    return out


STATS = {
    "documents": len(DOCUMENTS),
    "authorities": len({d["authority"] for d in DOCUMENTS}),
    "provisions": sum(len(d["provisions"]) for d in DOCUMENTS),
}

if __name__ == "__main__":
    print(STATS)
    covered = set()
    for d in DOCUMENTS:
        for _, _, dims, _ in d["provisions"]:
            covered.update(dims)
    all_dims = {d[0] for d in DIMENSIONS}
    print("dimensions covered:", len(covered), "/", len(all_dims))
    print("UNCOVERED:", sorted(all_dims - covered))
