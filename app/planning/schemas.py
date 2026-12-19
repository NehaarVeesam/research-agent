"""Define the structured plan returned by the research planner."""

from pydantic import BaseModel, ConfigDict, Field


class PlannedTask(BaseModel):
    """A focused research question and the criteria its answer should cover."""

    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1)
    coverage_criteria: list[str]  = Field(
        min_length=1,
        max_length=5
    )


class ResearchPlan(BaseModel):
    """Break one research objective into focused tasks.

    ResearchPlan
    ├── objective = "Compare PaperParse and VisionPages for scanned PDFs."
    └── tasks → list[PlannedTask]
        ├── PlannedTask
        │   ├── question = "What OCR support does PaperParse offer?"
        │   └── coverage_criteria → list[str]
        │       └── "Identify whether scanned PDFs require an optional integration."
        └── PlannedTask
            ├── question = "What OCR support does VisionPages offer?"
            └── coverage_criteria → list[str]
                └── "Identify the limitations of its built-in OCR."
    """

    model_config = ConfigDict(extra="forbid")
    objective : str = Field(min_length=1)
    tasks: list[PlannedTask] = Field(
        min_length=1,
        max_length=6
    )
