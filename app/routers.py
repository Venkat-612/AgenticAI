from __future__ import annotations

from fastapi import APIRouter, HTTPException
from .schemas import StudentProfile, EmploymentStat, SuggestionsResponse, RoadmapResponse
from rag.chains import get_student_profile, get_employment_stats, suggest_multi_paths, build_roadmap


router = APIRouter()


@router.get("/student/{roll_no}/profile", response_model=StudentProfile)
def student_profile(roll_no: str):
	try:
		profile = get_student_profile(roll_no)
		return profile
	except ValueError:
		raise HTTPException(status_code=404, detail="Student not found")


@router.get("/student/{roll_no}/multi-path-suggestions", response_model=SuggestionsResponse)
def multi_path_suggestions(roll_no: str):
	try:
		return suggest_multi_paths(roll_no)
	except ValueError:
		raise HTTPException(status_code=404, detail="Student not found")


@router.get("/student/{roll_no}/employment-stats", response_model=list[EmploymentStat])
def employment_stats(roll_no: str):
	try:
		profile = get_student_profile(roll_no)
		return get_employment_stats(profile["department"], profile["graduation_year"])
	except ValueError:
		raise HTTPException(status_code=404, detail="Student not found")


@router.get("/student/{roll_no}/roadmap", response_model=RoadmapResponse)
def roadmap(roll_no: str):
	try:
		return build_roadmap(roll_no)
	except ValueError:
		raise HTTPException(status_code=404, detail="Student not found")

