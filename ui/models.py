from dataclasses import dataclass, field
from datetime import date
from uuid import uuid4

from app.rag.models import Course

@dataclass
class StudyPlan:
    exam_name: str
    course: Course
    topics: list[str]
    exam_date: date | None
    uploaded_files: list
    description: str
    id: str = field(default_factory=lambda: str(uuid4()))

    @property
    def row(self) -> dict:
        return {
            "id": self.id,
            "exam_name": self.exam_name,
            "course": self.course.value,
            "exam_date": self.exam_date.isoformat() if self.exam_date else None,
            "description": self.description,
        }

    @property
    def topic_rows(self) -> list[dict]:
        return [{"plan_id": self.id, "name": name} for name in self.topics]

    @classmethod
    def from_row(cls, row: dict) -> "StudyPlan":
        return cls(
            exam_name=row["exam_name"],
            course=Course(row["course"]),
            topics=[t["name"] for t in row.get("study_plan_topics") or []],
            exam_date=date.fromisoformat(row["exam_date"]) if row["exam_date"] else None,
            uploaded_files=[],
            description=row.get("description", ""),
            id=row["id"],
        )
