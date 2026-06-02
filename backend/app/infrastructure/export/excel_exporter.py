"""ExcelExporter — generates the shipment BD as an .xlsx workbook."""

import io
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from app.domain.entities.shipment import Shipment


_HEADERS = [
    "ID",
    "Referencia",
    "Estado",
    "Tipo Carga",
    "Archivo PDF",
    "Cliente ID",
    "B/L Number",
    "Naviera",
    "Shipper",
    "Consignee",
    "Notify Party",
    "Vessel/Voyage",
    "Puerto Carga",
    "Puerto Descarga",
    "Fecha Embarque",
    "Flete",
    "# Bultos",
    "Peso Bruto (kg)",
    "Volumen (CBM)",
    "# Contenedores",
    "Novedad",
    "Creado",
    "Actualizado",
]

_HEADER_FILL = PatternFill("solid", fgColor="5B4BB7")
_HEADER_FONT = Font(color="FFFFFF", bold=True)


def _ef(extracted_data, field: str) -> str:
    if extracted_data is None:
        return ""
    ef = getattr(extracted_data, field, None)
    if ef is None:
        return ""
    return ef.value or ""


def export_shipments(shipments: list[Shipment]) -> bytes:
    """Return xlsx bytes for the given shipment list."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Embarques"

    for col_idx, header in enumerate(_HEADERS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = _HEADER_FONT
        cell.fill = _HEADER_FILL
        cell.alignment = Alignment(horizontal="center")

    for row_idx, s in enumerate(shipments, start=2):
        ed = s.extracted_data
        n_containers = len(ed.containers) if ed and ed.containers else 0
        ws.append([
            str(s.id),
            s.reference,
            s.status.value,
            s.cargo_type.value,
            s.source_pdf_filename,
            str(s.client_id),
            _ef(ed, "bl_number"),
            _ef(ed, "carrier_name"),
            _ef(ed, "shipper"),
            _ef(ed, "consignee"),
            _ef(ed, "notify_party"),
            _ef(ed, "vessel_and_voyage"),
            _ef(ed, "port_of_loading"),
            _ef(ed, "port_of_discharge"),
            _ef(ed, "shipped_on_board_date"),
            ed.freight_terms.value if ed and ed.freight_terms else "",
            _ef(ed, "number_of_packages"),
            _ef(ed, "gross_weight_kgs"),
            _ef(ed, "measurement_cbm"),
            n_containers,
            s.novelty_description or "",
            s.created_at.strftime("%Y-%m-%d %H:%M") if s.created_at else "",
            s.updated_at.strftime("%Y-%m-%d %H:%M") if s.updated_at else "",
        ])

    for col in ws.columns:
        max_len = max((len(str(cell.value or "")) for cell in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 50)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
