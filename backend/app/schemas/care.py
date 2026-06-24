from pydantic import BaseModel, ConfigDict


class CareSummary(BaseModel):
    """条目养护 JSONB（§3.6.3 固定键）。"""

    model_config = ConfigDict(extra="ignore")

    light: str | None = None
    watering: str | None = None
    soil: str | None = None
    hardiness_zone: str | None = None
    temperature_note: str | None = None
    fertilizer_note: str | None = None
    toxicity_note: str | None = None
    propagation_note: str | None = None
    distribution_note: str | None = None
    ventilation_note: str | None = None
    pest_disease_note: str | None = None

    @classmethod
    def from_json(cls, raw: object) -> "CareSummary":
        if isinstance(raw, dict):
            return cls.model_validate(raw)
        return cls()
