"""Correo component hierarchy (Decorator pattern base)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


class Correo(ABC):
    """Component interface for composable email messages."""

    @abstractmethod
    def get_asunto(self) -> str: ...

    @abstractmethod
    def get_cuerpo(self) -> str: ...

    @abstractmethod
    def get_cuerpo_html(self) -> str: ...


@dataclass
class CorreoBase(Correo):
    """Concrete component: plain email with subject and body."""

    asunto: str
    cuerpo: str
    cuerpo_html: str

    def get_asunto(self) -> str:
        return self.asunto

    def get_cuerpo(self) -> str:
        return self.cuerpo

    def get_cuerpo_html(self) -> str:
        return self.cuerpo_html
