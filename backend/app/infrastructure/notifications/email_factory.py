"""Factory Method: compose decorator chains and return (asunto, plain, html)."""

from app.domain.notifications.email_component import CorreoBase
from app.infrastructure.notifications.decorators import (
    DecoradorConfidencial,
    DecoradorFirma,
    DecoradorPrioridad,
)


def _escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def build_preaviso(
    *,
    client_name: str,
    reference: str,
    approval_url: str,
) -> tuple[str, str, str]:
    """Build preaviso email: [INFO] priority + firma.

    Returns (asunto, cuerpo_plain, cuerpo_html).
    """
    plain_body = (
        f"Estimado {client_name},\n\n"
        f"La documentación del embarque {reference} ha sido validada "
        "y está lista para su revisión. El PDF va adjunto a este correo.\n\n"
        f"Para aprobar la documentación, abra este enlace:\n{approval_url}\n\n"
        "Si no reconoce este envío, ignore este correo."
    )
    html_body = f"""<!DOCTYPE html>
<html lang="es">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head>
<body style="font-family:system-ui,sans-serif;line-height:1.5;color:#1a1a2e;max-width:560px;margin:0 auto;padding:24px">
  <p>Estimado <strong>{_escape(client_name)}</strong>,</p>
  <p>La documentación del embarque <strong>{_escape(reference)}</strong> ha sido validada
     y está lista para su revisión. El PDF va adjunto a este correo.</p>
  <p style="margin:28px 0">
    <a href="{_escape(approval_url)}"
       style="display:inline-block;background:#5b4bb7;color:#fff;text-decoration:none;
              padding:14px 28px;border-radius:8px;font-weight:600;font-size:16px">
      Aprobar documentación
    </a>
  </p>
  <p style="font-size:13px;color:#666">Si el botón no funciona, copie este enlace en el navegador:<br>
    <a href="{_escape(approval_url)}">{_escape(approval_url)}</a></p>
  <p style="font-size:12px;color:#888">Si no reconoce este envío, ignore este correo.</p>
</body>
</html>"""

    base = CorreoBase(
        asunto=f"Documentación lista — {reference}",
        cuerpo=plain_body,
        cuerpo_html=html_body,
    )
    correo = DecoradorFirma(DecoradorPrioridad(base, "INFO"))
    return correo.get_asunto(), correo.get_cuerpo(), correo.get_cuerpo_html()


def build_novedad(
    *,
    client_name: str,
    reference: str,
    description: str,
) -> tuple[str, str, str]:
    """Build novedad email: [IMPORTANTE] priority + firma + confidencial.

    Returns (asunto, cuerpo_plain, cuerpo_html).
    """
    plain_body = (
        f"Estimado {client_name},\n\n"
        f"Se ha registrado una novedad en el embarque {reference}:\n\n"
        f"{description}\n\n"
        "Nuestro equipo revisará la documentación y le informará sobre los pasos a seguir."
    )
    html_body = f"""<!DOCTYPE html>
<html lang="es">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head>
<body style="font-family:system-ui,sans-serif;line-height:1.5;color:#1a1a2e;max-width:560px;margin:0 auto;padding:24px">
  <p>Estimado <strong>{_escape(client_name)}</strong>,</p>
  <p>Se ha registrado una novedad en el embarque <strong>{_escape(reference)}</strong>:</p>
  <blockquote style="border-left:4px solid #f59e0b;margin:16px 0;padding:12px 16px;
                     background:#fffbeb;border-radius:0 8px 8px 0;color:#92400e">
    {_escape(description)}
  </blockquote>
  <p>Nuestro equipo revisará la documentación y le informará sobre los pasos a seguir.</p>
</body>
</html>"""

    base = CorreoBase(
        asunto=f"Novedad en embarque — {reference}",
        cuerpo=plain_body,
        cuerpo_html=html_body,
    )
    correo = DecoradorConfidencial(DecoradorFirma(DecoradorPrioridad(base, "IMPORTANTE")))
    return correo.get_asunto(), correo.get_cuerpo(), correo.get_cuerpo_html()
