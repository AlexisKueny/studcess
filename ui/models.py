from collections.abc import Sequence
from datetime import date
from dataclasses import dataclass

@dataclass
class StudyPlan:
    exam_name: str
    exam_subject: str | None
    topics: Sequence[str]
    exam_date: date | None
    uploaded_files: list
    description: str