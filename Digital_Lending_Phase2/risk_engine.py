"""Rule-based risk score used by both the dataset script and web app."""


def calculate_risk(row):
    """
    Calculate a score from 0 to 100 using the same rules as risk_assessment.py.
    Required keys: loan_grade, cb_person_default_on_file,
                   loan_percent_income, loan_int_rate.
    """
    risk_score = 0
    risk_factors = []

    grade_points = {"A": 5, "B": 10, "C": 20, "D": 35, "E": 40, "F": 45, "G": 50}
    grade_risk = grade_points.get(str(row["loan_grade"]).upper(), 0)
    risk_score += grade_risk
    if grade_risk >= 35:
        risk_factors.append("Higher-risk loan grade")

    if str(row["cb_person_default_on_file"]).upper() == "Y":
        risk_score += 20
        risk_factors.append("Previous default history")

    loan_income = float(row["loan_percent_income"])
    if loan_income <= 0.10:
        risk_score += 5
    elif loan_income <= 0.20:
        risk_score += 10
    elif loan_income <= 0.30:
        risk_score += 20
        risk_factors.append("High loan-to-income burden")
    elif loan_income <= 0.40:
        risk_score += 30
        risk_factors.append("Very high loan-to-income burden")
    else:
        risk_score += 35
        risk_factors.append("Extremely high loan-to-income burden")

    interest = float(row["loan_int_rate"])
    if interest <= 8:
        risk_score += 5
    elif interest <= 12:
        risk_score += 10
    elif interest <= 16:
        risk_score += 20
        risk_factors.append("Elevated interest rate")
    elif interest <= 20:
        risk_score += 30
        risk_factors.append("High interest rate")
    else:
        risk_score += 35
        risk_factors.append("Very high interest rate")

    risk_score = min(risk_score, 100)
    if risk_score < 30:
        risk_category = "Low Risk"
    elif risk_score < 60:
        risk_category = "Medium Risk"
    else:
        risk_category = "High Risk"

    return {
        "risk_score": int(risk_score),
        "risk_category": risk_category,
        "risk_factors": ", ".join(risk_factors),
    }
