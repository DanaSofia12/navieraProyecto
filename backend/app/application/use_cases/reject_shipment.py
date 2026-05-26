"""RejectShipment use case — Devolver to RECHAZADO from any non-terminal state."""

from uuid import UUID

from app.application.ports.event_publisher import EventPublisher
from app.application.ports.shipment_repository import ShipmentRepository
from app.domain.exceptions import ShipmentNotFoundError


class RejectShipmentUseCase:
    """Executive rejects (devuelve) a shipment: any state -> RECHAZADO."""

    def __init__(
        self,
        shipment_repo: ShipmentRepository,
        event_publisher: EventPublisher | None = None,
    ) -> None:
        self._shipment_repo = shipment_repo
        self._event_publisher = event_publisher

    async def execute(self, shipment_id: UUID, reason: str = "") -> None:
        shipment = await self._shipment_repo.get_by_id(shipment_id)
        if shipment is None:
            raise ShipmentNotFoundError(f"Shipment {shipment_id} not found")
        shipment.reject(reason)
        if self._event_publisher:
            for event in shipment.pull_events():
                await self._event_publisher.publish(event)
        await self._shipment_repo.save(shipment)
