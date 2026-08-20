from fastapi import APIRouter

from app import db

router = APIRouter(tags=["audit"])


@router.get("/api/workspaces/{workspace_id}/audit")
async def get_audit(workspace_id: str, limit: int = 500):
    events = await db.get_audit_log(workspace_id, limit=limit)
    return {"workspace_id": workspace_id, "events": events}
