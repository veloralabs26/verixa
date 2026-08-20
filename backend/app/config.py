"""Central paths and constants for the VERIXA backend."""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(BASE_DIR, "app")
SEED_DIR = os.path.join(APP_DIR, "seed")
PDFS_DIR = os.path.join(SEED_DIR, "pdfs")

DATA_DIR = os.environ.get("VERIXA_DATA_DIR", os.path.join(BASE_DIR, "data"))
os.makedirs(DATA_DIR, exist_ok=True)

SQLITE_PATH = os.environ.get("VERIXA_SQLITE_PATH", os.path.join(DATA_DIR, "verixa.db"))
QDRANT_PATH = os.environ.get("VERIXA_QDRANT_PATH", os.path.join(DATA_DIR, "qdrant"))

COLLECTION_NAME = "chunks"

# Single default workspace used by the demo, plus a decoy workspace used only
# by the tenant-isolation test to prove cross-workspace leakage cannot happen.
DEFAULT_WORKSPACE = "ksa-health"

# Dense vector size produced by TfidfLsaEmbedder (TruncatedSVD components).
DENSE_DIM = 128

# Retrieval sufficiency gate: minimum fused RRF score (after rerank) required
# before an /evaluate call is allowed to return a "finding" instead of
# abstaining with "no_evidence".
SUFFICIENCY_THRESHOLD = 0.02
