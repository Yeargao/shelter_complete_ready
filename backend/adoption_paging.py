"""Bounded presentation of an already ranked adoption catalog.
No model, eligibility, database write, or photo-source selection belongs here.
"""
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

class DisplayFilters(BaseModel):
    model_config = ConfigDict(extra='forbid')
    dewormed: Literal['yes'] | None = None
    vaccinated: Literal['yes'] | None = None
    sterilized: Literal['yes'] | None = None
    health: Literal['healthy'] | None = None

class BrowsePage(BaseModel):
    model_config = ConfigDict(extra='forbid')
    offset: int = Field(default=0, ge=0, strict=True)
    limit: int = Field(default=12, ge=1, le=24, strict=True)
    display_filters: DisplayFilters = Field(default_factory=DisplayFilters)


def present_ranked(result, page, photo_for):
    """Keep the legacy contract when page is omitted; filter after global ranking.

    Only selected rows receive previews, and offset is clamped to a valid last
    page if the eligible catalog changes. Rank remains the original global rank.
    """
    rows = result['recommendations']
    for rank, row in enumerate(rows, 1):
        row['rank'] = rank
    if page is not None:
        filters = page.display_filters.model_dump(exclude_none=True)
        rows = [row for row in rows if all(row.get(k) == v for k, v in filters.items())]
        total = len(rows)
        offset = page.offset if page.offset < total else (((total-1)//page.limit)*page.limit if total else 0)
        rows = rows[offset:offset+page.limit]
        result['recommendations'] = rows
        result['page'] = {'offset': offset, 'limit': page.limit, 'total': total}
    for row in rows:
        row['photo_preview'] = photo_for(row['animal_id'])
