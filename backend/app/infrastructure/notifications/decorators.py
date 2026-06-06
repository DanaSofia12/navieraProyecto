"""Email Decorator pattern — wraps Correo with cross-cutting concerns."""

from app.domain.notifications.email_component import Correo


class DecoradorCorreo(Correo):
    """Abstract decorator: delegates to wrapped Correo component."""

    def __init__(self, wrapped: Correo) -> None:
        self._wrapped = wrapped

    def get_asunto(self) -> str:
        return self._wrapped.get_asunto()

    def get_cuerpo(self) -> str:
        return self._wrapped.get_cuerpo()

    def get_cuerpo_html(self) -> str:
        return self._wrapped.get_cuerpo_html()


class DecoradorPrioridad(DecoradorCorreo):
    """Prepend priority tag to subject: [URGENTE] | [IMPORTANTE] | [INFO]."""

    _VALID = {"URGENTE", "IMPORTANTE", "INFO"}

    def __init__(self, wrapped: Correo, nivel: str = "INFO") -> None:
        super().__init__(wrapped)
        if nivel not in self._VALID:
            msg = f"nivel must be one of {self._VALID}"
            raise ValueError(msg)
        self._nivel = nivel

    def get_asunto(self) -> str:
        return f"[{self._nivel}] {self._wrapped.get_asunto()}"


class DecoradorFirma(DecoradorCorreo):
    """Append corporate signature to plain and HTML body."""

    _PLAIN_FIRMA = (
        "\n\n---\n"
        "Equipo Naviera | Gestión Documental\n"
        "Este correo fue generado automáticamente.\n"
    )
    _HTML_FIRMA = (
        "<hr style='border:none;border-top:1px solid #ddd;margin:24px 0'>"
        "<p style='font-size:12px;color:#888'>"
        "Equipo Naviera | Gestión Documental<br>"
        "Este correo fue generado automáticamente."
        "</p>"
    )

    def get_cuerpo(self) -> str:
        return self._wrapped.get_cuerpo() + self._PLAIN_FIRMA

    def get_cuerpo_html(self) -> str:
        html = self._wrapped.get_cuerpo_html()
        insert_at = html.rfind("</body>")
        if insert_at == -1:
            return html + self._HTML_FIRMA
        return html[:insert_at] + self._HTML_FIRMA + html[insert_at:]


class DecoradorConfidencial(DecoradorCorreo):
    """Append confidentiality notice."""

    _PLAIN_AVISO = (
        "\n\nCONFIDENCIAL: Este mensaje y sus adjuntos son confidenciales y "
        "están destinados exclusivamente al destinatario indicado.\n"
    )
    _HTML_AVISO = (
        "<p style='font-size:11px;color:#999;border-top:1px solid #eee;"
        "padding-top:8px;margin-top:16px'>"
        "CONFIDENCIAL: Este mensaje y sus adjuntos son confidenciales y "
        "están destinados exclusivamente al destinatario indicado."
        "</p>"
    )

    def get_cuerpo(self) -> str:
        return self._wrapped.get_cuerpo() + self._PLAIN_AVISO

    def get_cuerpo_html(self) -> str:
        html = self._wrapped.get_cuerpo_html()
        insert_at = html.rfind("</body>")
        if insert_at == -1:
            return html + self._HTML_AVISO
        return html[:insert_at] + self._HTML_AVISO + html[insert_at:]
