"""Email template helpers — thin wrappers around email_factory (kept for backward compat)."""

from app.infrastructure.notifications.email_factory import build_preaviso


def build_approval_email(
    *,
    client_name: str,
    reference: str,
    approval_url: str,
) -> tuple[str, str]:
    """Return (plain_text, html) for the approval notification email."""
    _, plain, html = build_preaviso(
        client_name=client_name,
        reference=reference,
        approval_url=approval_url,
    )
    return plain, html


def _escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )
