"""Structured errors for diagram-draw.

Every user-facing failure carries a stable code, a target id/field when known,
and a concrete repair suggestion.  The CLI prints this instead of a traceback.
"""

from __future__ import annotations


class DiagramError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        *,
        target: str | None = None,
        field: str | None = None,
        suggestion: str | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.target = target
        self.field = field
        self.suggestion = suggestion

    def format(self) -> str:
        bits = [f"[{self.code}] {self.message}"]
        if self.target:
            bits.append(f"target={self.target}")
        if self.field:
            bits.append(f"field={self.field}")
        if self.suggestion:
            bits.append(f"建议: {self.suggestion}")
        return " | ".join(bits)


class SchemaError(DiagramError):
    pass


class LayoutError(DiagramError):
    pass


class RoutingError(DiagramError):
    pass


class RuleError(DiagramError):
    pass


class ExportError(DiagramError):
    pass


class PatchError(DiagramError):
    pass
