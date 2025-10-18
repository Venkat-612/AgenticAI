from __future__ import annotations

from typing import Dict, Any, List
import pandas as pd

from utils.config import DATA_DIR, TOP_K
from .vectorstore import build_or_load_store, Document as VSDocument


def _load_students_df() -> pd.DataFrame:
	return pd.read_csv(DATA_DIR / "students.csv")


def _load_employment_df() -> pd.DataFrame:
	return pd.read_csv(DATA_DIR / "employment_stats.csv")


def _load_scholarships_df() -> pd.DataFrame:
	return pd.read_csv(DATA_DIR / "scholarships.csv")


def _load_events_df() -> pd.DataFrame:
	return pd.read_csv(DATA_DIR / "events.csv")


def get_student_profile(roll_no: str) -> Dict[str, Any]:
	df = _load_students_df()
	row = df.loc[df["roll_no"] == roll_no]
	if row.empty:
		raise ValueError("Student not found")
	r = row.iloc[0]
	return {
		"roll_no": r["roll_no"],
		"department": r["department"],
		"name": r["name"],
		"graduation_year": int(r["graduation_year"]),
		"gpa": float(r["gpa"]),
		"skills": str(r["skills"]).split(";"),
		"interests": str(r["interests"]).split(";"),
		"extracurriculars": str(r["extracurriculars"]).split(";"),
		"achievements": str(r["achievements"]).split(";"),
	}


def _query_related_texts(query: str, k: int = TOP_K) -> List[VSDocument]:
	store = build_or_load_store()
	return store.search(query, top_k=k)


def get_employment_stats(department: str, year: int) -> List[Dict[str, Any]]:
	emp = _load_employment_df()
	rows = emp[(emp["department"] == department) & (emp["year"] == year)]
	if rows.empty:
		rows = emp[emp["department"] == department]
	return [
		{
			"role": r["role"],
			"employment_rate": float(r["employment_rate"]),
			"median_ctc_lpa": float(r["median_ctc_lpa"]),
			"year": int(r["year"]),
			"demand_level": r["demand_level"],
		}
		for _, r in rows.iterrows()
	]


def suggest_multi_paths(roll_no: str) -> Dict[str, Any]:
	profile = get_student_profile(roll_no)
	query = (
		f"{profile['department']} {profile['skills']} {profile['interests']} "
		f"{profile['extracurriculars']} {profile['achievements']}"
	)
	results = _query_related_texts(query, k=10)

	# Separate
	academic_related: List[VSDocument] = [d for d in results if d.metadata.get("type") in ("student", "employment")]
	extra_related: List[VSDocument] = [d for d in results if d.metadata.get("type") in ("scholarship", "event")]

	# Build Academic suggestions
	emp_stats = get_employment_stats(profile["department"], profile["graduation_year"])
	academic_roles = [s["role"] for s in emp_stats][:3]
	academic = {
		"pathway": "Academic",
		"opportunities": academic_roles,
		"employment_success": [
			{
				"role": s["role"],
				"employment_rate": s["employment_rate"],
				"median_ctc_lpa": s["median_ctc_lpa"],
				"year": s["year"],
				"demand_level": s["demand_level"],
			}
			for s in emp_stats[:3]
		],
	}

	# Sports/Arts/Leadership suggestions (category-aware and tailored)
	strengths = [s.strip().lower() for s in profile["extracurriculars"] + profile["achievements"]]
	strengths_text = " ".join(strengths)

	def detect_category_and_tags(text: str) -> tuple[str, str]:
		# Detect broad category and a specific tag if present
		sports_map = {
			"football": ["football", "striker", "forward", "midfielder"],
			"cricket": ["cricket", "batsman", "bowler", "all-rounder", "wicket"],
			"basketball": ["basketball", "guard", "forward", "center"],
			"athletics": ["athletics", "sprint", "relay", "long jump", "track"],
		}
		arts_map = {
			"bharatanatyam": ["bharatanatyam", "arangetram"],
			"dance": ["dance", "choreography", "dancer"],
			"music": ["music", "vocal", "instrument"],
			"theatre": ["theatre", "drama", "stage"],
			"photography": ["photography", "photographer"],
		}
		leadership_map = {
			"ncc": ["ncc"],
			"nss": ["nss"],
			"debate": ["debate", "parliament"],
			"mun": ["model united", "mun"],
		}
		for tag, kws in sports_map.items():
			if any(kw in text for kw in kws):
				return "Sports", tag
		for tag, kws in arts_map.items():
			if any(kw in text for kw in kws):
				return "Arts", tag
		for tag, kws in leadership_map.items():
			if any(kw in text for kw in kws):
				return "Leadership", tag
		return "General", "general"

	category, specific_tag = detect_category_and_tags(strengths_text)

	sch_df = _load_scholarships_df()
	ev_df = _load_events_df()
	if category == "General":
		sx = sch_df
		evx = ev_df
	else:
		sx = sch_df[sch_df["category"].str.lower() == category.lower()]
		evx = ev_df[ev_df["category"].str.lower() == category.lower()]

	schols = sx.to_dict(orient="records")[:3]
	events = evx.to_dict(orient="records")[:3]

	# Suggested parallel careers (refined by specific tag when possible)
	parallel_careers_map: Dict[str, List[str]] = {
		"football": ["Professional Footballer", "Youth Coach", "Performance Analyst"],
		"cricket": ["Professional Cricketer", "Cricket Coach", "Sports Analyst"],
		"basketball": ["Pro Player", "Strength & Conditioning Coach", "Talent Scout"],
		"athletics": ["Track Athlete", "Athletic Trainer", "Physiotherapist"],
		"bharatanatyam": ["Classical Performer", "Choreographer", "Arts Educator"],
		"dance": ["Performer", "Choreographer", "Studio Owner"],
		"music": ["Performer", "Composer", "Sound Producer"],
		"theatre": ["Actor", "Director", "Production Manager"],
		"photography": ["Photographer", "Content Creator", "Visual Producer"],
		"ncc": ["Defense Services", "Disaster Management Lead", "Operations Supervisor"],
		"nss": ["Program Coordinator", "Community Development Officer", "CSR Associate"],
		"debate": ["Policy Analyst", "Communications Specialist", "Civil Services"],
		"mun": ["IR Analyst", "Diplomacy Fellow", "Program Manager"],
		"general": ["Community Leader", "Club President", "Event Coordinator"],
	}
	parallel_careers = parallel_careers_map.get(specific_tag, parallel_careers_map["general"])

	athletics = {
		"pathway": "Sports/Extracurricular",
		"opportunities": [s["program"] for s in schols] + [e["event"] for e in events],
		"employment_success": [
			{"note": f"{category} opportunities matched for {specific_tag}"}
		],
		"parallel_careers": parallel_careers,
	}

	# Hybrid
	hybrid = {
		"pathway": "Hybrid",
		"opportunities": academic_roles[:2] + parallel_careers[:2],
		"employment_success": academic["employment_success"][:2] + [{"note": f"{category} scholarships/events as profile enhancers"}],
	}

	return {
		"profile": profile,
		"suggestions": {
			"academic": academic,
			"sports": athletics,
			"hybrid": hybrid,
		},
	}


def build_roadmap(roll_no: str) -> Dict[str, Any]:
	profile = get_student_profile(roll_no)
	dept = profile["department"]
	short_term_academic = [
		"Complete 1-2 certifications aligned with target role",
		"Apply for summer internship or research assistantship",
		"Build 2 portfolio projects with GitHub README and demos",
	]
	long_term_academic = [
		"Prepare for GATE/Graduate programs or company-specific interviews",
		"Network via alumni and LinkedIn; attend 2 hackathons",
	]
	short_term_sports = [
		"Enroll in structured training 3x weekly",
		"Participate in inter-college tournaments; document achievements",
		"Apply to relevant scholarships/events window",
	]
	long_term_sports = [
		"Compete at state/university level; pursue certifications (coaching/levels)",
		"Build athlete/artist portfolio site and reel",
	]
	short_term_hybrid = [
		"Plan weekly calendar balancing academics and training (2-1 split)",
		"Select internships that value extracurricular leadership",
	]
	long_term_hybrid = [
		"Target roles leveraging leadership/teamwork; apply with extracurricular highlights",
	]
	return {
		"academic": {"short_term": short_term_academic, "long_term": long_term_academic},
		"sports": {"short_term": short_term_sports, "long_term": long_term_sports},
		"hybrid": {"short_term": short_term_hybrid, "long_term": long_term_hybrid},
	}

