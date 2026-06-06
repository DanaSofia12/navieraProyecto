"""RegisterNovelty use case."""

from uuid import UUID

from app.application.ports.client_repository import ClientRepository
from app.application.ports.notifier import Notifier
from app.application.ports.shipment_repository import ShipmentRepository
from app.domain.exceptions import ClientNotFoundError, ShipmentNotFoundError
from app.domain.value_objects.shipment_status import ShipmentStatus
from app.infrastructure.notifications.email_factory import build_novedad


class RegisterNoveltyUseCase:
    """Register a novelty: APROBADO_CLIENTE -> CON_NOVEDAD -> EN_VALIDACION.

    Sends novedad email to client when notifier + client_repo are provided.
    """

    def __init__(
        self,
        shipment_repo: ShipmentRepository,
        notifier: Notifier | None = None,
        client_repo: ClientRepository | None = None,
    ) -> None:
        self._shipment_repo = shipment_repo
        self._notifier = notifier
        self._client_repo = client_repo

    async def execute(
        self,
        shipment_id: UUID,
        description: str,
    ) -> None:
        """Register novelty description, transition, and notify client."""
        shipment = await self._shipment_repo.get_by_id(shipment_id)
        if shipment is None:
            raise ShipmentNotFoundError(f"Shipment {shipment_id} not found")
        if shipment.status != ShipmentStatus.APROBADO_CLIENTE:
            from app.domain.exceptions import ValidationIncompleteError

            raise ValidationIncompleteError(
                "Novelty can only be registered after client approval"
            )
        shipment.register_novelty(description)
        shipment.transition_to(ShipmentStatus.EN_VALIDACION)
        await self._shipment_repo.save(shipment)

        if self._notifier is not None and self._client_repo is not None:
            client = await self._client_repo.get_by_id(shipment.client_id)
            if client is None:
                raise ClientNotFoundError(f"Client {shipment.client_id} not found")
            subject, plain, html = build_novedad(
                client_name=client.name,
                reference=shipment.reference,
                description=description,
            )
            await self._notifier.notify(
                client.email,
                subject=subject,
                body=plain,
                html_body=html,
                attachment_path=None,
                shipment_id=shipment_id,
            )
