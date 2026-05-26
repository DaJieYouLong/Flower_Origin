from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SourceItem(BaseModel):
    """条目级来源数组元素（§3.6.4）。"""

    model_config = ConfigDict(extra="ignore")

    source_url: str = Field(min_length=1)
    license: str = Field(min_length=1)
    scraped_at: datetime | str | None = None
    verified_by_admin: bool = False
    source_id: str | None = None
    display_name: str | None = None

    @classmethod
    def from_json_list(cls, raw: object) -> list["SourceItem"]:
        if not isinstance(raw, list):
            return []
        items: list[SourceItem] = []
        for entry in raw:
            if isinstance(entry, dict):
                try:
                    items.append(cls.model_validate(entry))
                except Exception:
                    continue
        return items
