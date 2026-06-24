from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.core.botanical_enums import (
    BLOOM_SEASON_TAGS,
    DISPLAY_ROLES,
    FLOWER_COLORS,
    FLOWER_SYMMETRY,
    INFLORESCENCE_TYPE,
    LEAF_PERSISTENCE,
    LEAF_PHYLOTAXY,
    LEAF_SHAPE_SIMPLE,
    LEAF_TEXTURE,
    PLANT_HABIT,
)


def _sanitize_optional_enum(value: Any, allowed: frozenset[str]) -> str | None:
    if not isinstance(value, str):
        return None
    return value if value in allowed else None


def _sanitize_list_enum(values: Any, allowed: frozenset[str]) -> list[str]:
    if not isinstance(values, list):
        return []
    return [value for value in values if isinstance(value, str) and value in allowed]


class PhenologySummary(BaseModel):
    bloom_month_start: int | None = Field(default=None, ge=1, le=12)
    bloom_month_end: int | None = Field(default=None, ge=1, le=12)
    bloom_season_tags: list[str] = Field(default_factory=list)

    @field_validator("bloom_season_tags")
    @classmethod
    def validate_season_tags(cls, values: list[str]) -> list[str]:
        for value in values:
            if value not in BLOOM_SEASON_TAGS:
                raise ValueError(f"invalid bloom_season_tag: {value}")
        return values

    @classmethod
    def from_storage(cls, raw: dict[str, Any] | None) -> "PhenologySummary":
        data = raw if isinstance(raw, dict) else {}
        bloom_month_start = data.get("bloom_month_start")
        bloom_month_end = data.get("bloom_month_end")
        return cls(
            bloom_month_start=bloom_month_start if isinstance(bloom_month_start, int) else None,
            bloom_month_end=bloom_month_end if isinstance(bloom_month_end, int) else None,
            bloom_season_tags=_sanitize_list_enum(data.get("bloom_season_tags"), BLOOM_SEASON_TAGS),
        )


class MorphologySummary(BaseModel):
    plant_habit: str | None = None
    leaf_phylotaxy: str | None = None
    leaf_shape_simple: str | None = None
    leaf_texture: str | None = None
    leaf_persistence: str | None = None
    inflorescence_type: str | None = None
    flower_symmetry: str | None = None
    flower_colors: list[str] = Field(default_factory=list)
    display_roles: list[str] = Field(default_factory=list)

    @field_validator("plant_habit")
    @classmethod
    def validate_plant_habit(cls, value: str | None) -> str | None:
        if value is not None and value not in PLANT_HABIT:
            raise ValueError(f"invalid plant_habit: {value}")
        return value

    @field_validator("leaf_phylotaxy")
    @classmethod
    def validate_leaf_phylotaxy(cls, value: str | None) -> str | None:
        if value is not None and value not in LEAF_PHYLOTAXY:
            raise ValueError(f"invalid leaf_phylotaxy: {value}")
        return value

    @field_validator("leaf_shape_simple")
    @classmethod
    def validate_leaf_shape_simple(cls, value: str | None) -> str | None:
        if value is not None and value not in LEAF_SHAPE_SIMPLE:
            raise ValueError(f"invalid leaf_shape_simple: {value}")
        return value

    @field_validator("leaf_texture")
    @classmethod
    def validate_leaf_texture(cls, value: str | None) -> str | None:
        if value is not None and value not in LEAF_TEXTURE:
            raise ValueError(f"invalid leaf_texture: {value}")
        return value

    @field_validator("leaf_persistence")
    @classmethod
    def validate_leaf_persistence(cls, value: str | None) -> str | None:
        if value is not None and value not in LEAF_PERSISTENCE:
            raise ValueError(f"invalid leaf_persistence: {value}")
        return value

    @field_validator("inflorescence_type")
    @classmethod
    def validate_inflorescence_type(cls, value: str | None) -> str | None:
        if value is not None and value not in INFLORESCENCE_TYPE:
            raise ValueError(f"invalid inflorescence_type: {value}")
        return value

    @field_validator("flower_symmetry")
    @classmethod
    def validate_flower_symmetry(cls, value: str | None) -> str | None:
        if value is not None and value not in FLOWER_SYMMETRY:
            raise ValueError(f"invalid flower_symmetry: {value}")
        return value

    @field_validator("flower_colors")
    @classmethod
    def validate_flower_colors(cls, values: list[str]) -> list[str]:
        for value in values:
            if value not in FLOWER_COLORS:
                raise ValueError(f"invalid flower_color: {value}")
        return values

    @field_validator("display_roles")
    @classmethod
    def validate_display_roles(cls, values: list[str]) -> list[str]:
        for value in values:
            if value not in DISPLAY_ROLES:
                raise ValueError(f"invalid display_role: {value}")
        return values

    @classmethod
    def from_storage(cls, raw: dict[str, Any] | None) -> "MorphologySummary":
        data = raw if isinstance(raw, dict) else {}
        return cls(
            plant_habit=_sanitize_optional_enum(data.get("plant_habit"), PLANT_HABIT),
            leaf_phylotaxy=_sanitize_optional_enum(data.get("leaf_phylotaxy"), LEAF_PHYLOTAXY),
            leaf_shape_simple=_sanitize_optional_enum(data.get("leaf_shape_simple"), LEAF_SHAPE_SIMPLE),
            leaf_texture=_sanitize_optional_enum(data.get("leaf_texture"), LEAF_TEXTURE),
            leaf_persistence=_sanitize_optional_enum(data.get("leaf_persistence"), LEAF_PERSISTENCE),
            inflorescence_type=_sanitize_optional_enum(data.get("inflorescence_type"), INFLORESCENCE_TYPE),
            flower_symmetry=_sanitize_optional_enum(data.get("flower_symmetry"), FLOWER_SYMMETRY),
            flower_colors=_sanitize_list_enum(data.get("flower_colors"), FLOWER_COLORS),
            display_roles=_sanitize_list_enum(data.get("display_roles"), DISPLAY_ROLES),
        )
