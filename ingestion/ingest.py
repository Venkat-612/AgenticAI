from __future__ import annotations

import csv
import random
from pathlib import Path
from typing import List, Dict

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def _read_students(path: Path) -> pd.DataFrame:
	return pd.read_csv(path)


def _generate_student_rows(existing: pd.DataFrame, target_per_dept: int = 50) -> pd.DataFrame:
	departments = existing["department"].unique().tolist()
	base_skills = {
		"CSE": ["Python", "DSA", "ML", "Systems"],
		"ECE": ["VHDL", "Verilog", "Embedded", "Signal Processing"],
		"ME": ["SolidWorks", "Thermo", "Manufacturing", "Robotics"],
		"CIV": ["AutoCAD", "Surveying", "Project Mgmt", "GIS"],
		"IT": ["Java", "Web", "Databases", "UI/UX"],
		"EEE": ["Power Systems", "Control", "Python", "Matlab"],
		"BIO": ["Bioinformatics", "R", "Genomics", "ML"],
	}
	interest_pool = [
		["AI", "Robotics"], ["IoT", "VLSI"], ["Automotive", "Aero"], ["Sustainable Design", "GIS"],
		["Web", "UI/UX"], ["Energy", "EVs"], ["Genomics", "ML"],
	]
	extra_pool = [
		"Football; NCC", "Cricket", "Basketball; Debate", "Bharatanatyam; Photography", "Music", "Theatre", "NSS", "Athletics", ""
	]
	ach_pool = [
		"State-level football striker", "District cricket captain", "Zone basketball guard", "Arangetram completed", "NCC cadre", "NSS lead", "National theatre finalist", "SIH finalist", ""
	]

	rows: List[Dict[str, str]] = []
	for dept in departments:
		current = existing[existing["department"] == dept]
		need = max(0, target_per_dept - len(current))
		for i in range(need):
			idx = len(current) + i + 1
			roll = f"{dept}{22000 + idx:05d}" if dept not in ("CSE", "ECE", "ME", "CIV", "IT", "EEE", "BIO") else f"{dept}{22000 + idx:05d}".replace(dept, dept)
			name = f"{dept} Student {idx}"
			year = random.choice([2024, 2025, 2026])
			gpa = round(random.uniform(5.5, 9.9), 1)
			sk = "; ".join(random.sample(base_skills.get(dept, ["Communication", "Teamwork", "Basics"]), k=2))
			interests = "; ".join(random.choice(interest_pool))
			extra = random.choice(extra_pool)
			ach = random.choice(ach_pool)
			rows.append({
				"roll_no": roll,
				"department": dept,
				"name": name,
				"graduation_year": str(year),
				"gpa": str(gpa),
				"skills": sk,
				"interests": interests,
				"extracurriculars": extra,
				"achievements": ach,
			})
	return pd.DataFrame(rows)


def expand_students_to_50_per_dept(target_per_dept: int = 50) -> Path:
	path = DATA_DIR / "students.csv"
	df = _read_students(path)
	additional = _generate_student_rows(df, target_per_dept=target_per_dept)
	if not additional.empty:
		combined = pd.concat([df, additional], ignore_index=True)
		combined.to_csv(path, index=False, quoting=csv.QUOTE_MINIMAL)
		return path
	return path


if __name__ == "__main__":
	print(expand_students_to_50_per_dept())


