from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import AgentActionLog, PermissionLevel
from typing import Any, Dict, Optional

class AgentActionService:
    @staticmethod
    async def log_action(
        db: AsyncSession,
        business_id: int,
        action_type: str,
        details: Dict[str, Any],
        impact_value: Optional[float] = None,
        authorized_by: str = "AUTO",
        permission_level: PermissionLevel = PermissionLevel.LEVEL_1_AUTO
    ):
        log_entry = AgentActionLog(
            business_id=business_id,
            action_type=action_type,
            details=details,
            impact_value=impact_value,
            authorized_by=authorized_by,
            permission_level=permission_level
        )
        db.add(log_entry)
        await db.commit()
        return log_entry
