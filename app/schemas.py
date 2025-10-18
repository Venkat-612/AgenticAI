from __future__ import annotations

from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class StudentProfile(BaseModel):
	roll_no: str
	department: str
	name: str
	graduation_year: int
	gpa: float
	skills: List[str]
	interests: List[str]
	extracurriculars: List[str]
	achievements: List[str]


class EmploymentStat(BaseModel):
	role: str
	employment_rate: float
	median_ctc_lpa: float
	year: int
	demand_level: str


class Pathway(BaseModel):
	pathway: str
	opportunities: List[str]
	employment_success: List[Dict[str, Any]]
	parallel_careers: Optional[List[str]] = None


class SuggestionsResponse(BaseModel):
	profile: StudentProfile
	suggestions: Dict[str, Pathway]


class RoadmapItem(BaseModel):
	short_term: List[str]
	long_term: List[str]


class RoadmapResponse(BaseModel):
	academic: RoadmapItem
	sports: RoadmapItem
	hybrid: RoadmapItem

