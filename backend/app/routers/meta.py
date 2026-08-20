from fastapi import APIRouter

from app.seed.corpus import DIMENSIONS, FACTORS, PIPELINE_NODES

router = APIRouter(tags=["meta"])


@router.get("/api/meta/dimensions")
def list_dimensions():
    return {
        "factors": FACTORS,
        "dimensions": [
            {"id": d[0], "name": d[1], "name_ar": d[2], "factors": d[3]}
            for d in DIMENSIONS
        ],
    }


@router.get("/api/meta/nodes")
def list_nodes():
    return {
        "nodes": [
            {"id": n[0], "name": n[1], "name_ar": n[2], "description": n[3], "description_ar": n[4]}
            for n in PIPELINE_NODES
        ]
    }
