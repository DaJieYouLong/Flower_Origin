from pydantic import BaseModel, Field


class BrowseTaxonomyFacets(BaseModel):
    taxon_class: list[str] = Field(default_factory=list)
    taxon_order: list[str] = Field(default_factory=list)
    family: list[str] = Field(default_factory=list)
    genus: list[str] = Field(default_factory=list)
