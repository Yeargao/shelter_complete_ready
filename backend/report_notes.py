"""Normalize absent optional text without changing substantive evidence."""
from typing import Annotated
from pydantic import BeforeValidator
def empty_note(value):
    return '' if value is None or (isinstance(value,str) and not value.strip()) else value
def amendment_note(value):
    # None preserves existing note; blank clears it.
    return None if value is None else empty_note(value)
OptionalNote=Annotated[str,BeforeValidator(empty_note)]
AmendmentNote=Annotated[str | None,BeforeValidator(amendment_note)]
