"""Boundary for a simulated OCR provider."""

import re

from pydantic import BaseModel, Field


class Scan(BaseModel):
    text: str = Field(max_length=512)
    confidence: float = Field(ge=0, le=1)

    def candidate(self) -> str | None:
        lines = [
            line.strip()
            for line in self.text.splitlines()
            if re.match(r"^\s*model\b", line, re.I)
        ]
        if len(lines) != 1 or self.confidence < 0.9:
            return None
        match = re.fullmatch(r"MODEL\s*:\s*([A-Z]+-\d{2})", lines[0].upper(), re.ASCII)
        return match[1] if match else None
