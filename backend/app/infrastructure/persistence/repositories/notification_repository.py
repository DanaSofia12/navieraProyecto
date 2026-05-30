"""SQLAlchemy NotificationRepository — persists sent/failed notification records."""

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.persistence.models import NotificationModel


class NotificationRepository:
    """Persist notification records (Observer pattern sink)."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def record_sent(
        self,
        *,
        recipient: str,
        subject: str,
        notification_type: str = "PREAVISO",
        shipment_id: UUID | None = None,
    ) -> None:
        model = NotificationModel(
            id=str(uuid4()),
            shipment_id=str(shipment_id) if shipment_id else None,
            notification_type=notification_type,
            recipient=recipient,
            subject=subject,
            status="SENT",
            sent_at=datetime.now(UTC).replace(tzinfo=None),
        )
        self._session.add(model)
        await self._session.commit()

    async def record_failed(
        self,
        *,
        recipient: str,
        subject: str,
        notification_type: str = "PREAVISO",
        shipment_id: UUID | None = None,
    ) -> None:
        model = NotificationModel(
            id=str(uuid4()),
            shipment_id=str(shipment_id) if shipment_id else None,
            notification_type=notification_type,
            recipient=recipient,
            subject=subject,
            status="FAILED",
        )
        self._session.add(model)
        await self._session.commit()
