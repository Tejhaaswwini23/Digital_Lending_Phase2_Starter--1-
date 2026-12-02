from pathlib import Path
import os
import sqlite3
from datetime import datetime

import pandas as pd
import markdown
import plotly.express as px
import plotly.io as pio
from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv

from risk_engine import calculate_risk

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
DATA_FILE = BASE_DIR / "risk_assessment_results.csv"
DB_FILE = BASE_DIR / "assessment_history.db"

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-for-local-demo")

@app.template_filter("markdown")
def markdown_filter(text):
    return markdown.markdown(text, extensions=["extra"])


def load_results():
    """Load the already-scored dataset used by the dashboard."""
    if not DATA_FILE.exists():
        return None
    df = pd.read_csv(DATA_FILE)
    required = {"loan_status", "risk_category", "risk_score", "loan_grade"}
    if not required.issubset(df.columns):
        raise ValueError("The CSV is missing required columns: " + ", ".join(sorted(required - set(df.columns))))
    return df


def init_db():
    with sqlite3.connect(DB_FILE) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS assessment_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                loan_grade TEXT NOT NULL,
                previous_default TEXT NOT NULL,
                loan_percent_income REAL NOT NULL,
                loan_int_rate REAL NOT NULL,
                risk_score INTEGER NOT NULL,
                risk_category TEXT NOT NULL,
                risk_factors TEXT
            )
        """)
        con.commit()


def save_assessment(form_values, result):
    with sqlite3.connect(DB_FILE) as con:
        con.execute("""
            INSERT INTO assessment_history
            (created_at, loan_grade, previous_default, loan_percent_income,
             loan_int_rate, risk_score, risk_category, risk_factors)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(timespec="seconds"),
            form_values["loan_grade"],
            form_values["previous_default"],
            form_values["loan_percent_income"],
            form_values["loan_int_rate"],
            result["risk_score"],
            result["risk_category"],
            result["risk_factors"],
        ))
        con.commit()


def get_recent_history(limit=8):
    with sqlite3.connect(DB_FILE) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(
            "SELECT * FROM assessment_history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]


def build_charts(df):

    # Keep chart labels explicit: loan_status 1 means default.
    category_order = ["Low Risk", "Medium Risk", "High Risk"]

    category_counts = (
        df["risk_category"].value_counts()
        .reindex(category_order, fill_value=0)
        .rename_axis("Risk category")
        .reset_index(name="Borrowers")
    )

    # Chart 1: Risk distribution
    fig_risk = px.pie(
        category_counts,
        names="Risk category",
        values="Borrowers",
        hole=0.58,
        title="Borrowers by Risk Category",
        color="Risk category",
        color_discrete_map={
            "Low Risk": "#22a06b",
            "Medium Risk": "#e3a008",
            "High Risk": "#e05252",
        },
    )

    fig_risk.update_traces(
        textposition="inside",
        textinfo="percent",
        insidetextorientation="horizontal",
        hovertemplate="%{label}<br>Borrowers: %{value:,}<br>Share: %{percent}<extra></extra>",
    )

    fig_risk.update_layout(
        autosize=True,
        height=340,
        margin=dict(l=20, r=20, t=65, b=25),
        title=dict(
            x=0.04,
            xanchor="left",
            font=dict(size=16),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.12,
            xanchor="center",
            x=0.5,
            font=dict(size=10),
        ),
        font=dict(family="Arial, sans-serif", size=12),
    )

    risk_chart = pio.to_html(
        fig_risk,
        full_html=False,
        include_plotlyjs="cdn",
        config={"displayModeBar": False, "responsive": True},
    )

    # Calculate observed default rates by risk category.
    default_rates = (
        df.groupby("risk_category", observed=False)["loan_status"]
        .mean()
        .mul(100)
        .reindex(category_order)
        .dropna()
        .rename("Observed default rate")
        .reset_index()
    )

    # Chart 2: Observed default rate
    fig_default = px.bar(
        default_rates,
        x="risk_category",
        y="Observed default rate",
        title="Observed Default Rate",
        labels={
            "risk_category": "Risk category",
            "Observed default rate": "Default rate (%)",
        },
        color="risk_category",
        color_discrete_map={
            "Low Risk": "#22a06b",
            "Medium Risk": "#e3a008",
            "High Risk": "#e05252",
        },
        text_auto=".1f",
        category_orders={"risk_category": category_order},
    )

    fig_default.update_traces(
        texttemplate="%{y:.1f}%",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{x}<br>Observed default rate: %{y:.2f}%<extra></extra>",
    )

    fig_default.update_layout(
        autosize=True,
        height=340,
        showlegend=False,
        margin=dict(l=55, r=25, t=65, b=65),
        title=dict(
            x=0.04,
            xanchor="left",
            font=dict(size=16),
        ),
        xaxis=dict(
            title="Risk category",
            tickangle=0,
            automargin=True,
        ),
        yaxis=dict(
            title="Default rate (%)",
            range=[0, 60],
            ticksuffix="%",
            automargin=True,
            gridcolor="#e8edf5",
        ),
        font=dict(family="Arial, sans-serif", size=11),
    )

    default_chart = pio.to_html(
        fig_default,
        full_html=False,
        include_plotlyjs=False,
        config={"displayModeBar": False, "responsive": True},
    )

    # Chart 3: Loan grade distribution
    grade_counts = (
        df["loan_grade"]
        .value_counts()
        .reindex(list("ABCDEFG"), fill_value=0)
        .rename_axis("Loan grade")
        .reset_index(name="Borrowers")
    )

    fig_grade = px.bar(
        grade_counts,
        x="Loan grade",
        y="Borrowers",
        title="Borrowers by Loan Grade",
        text_auto=".2s",
        labels={
            "Loan grade": "Loan grade",
            "Borrowers": "Number of borrowers",
        },
    )

    fig_grade.update_traces(
        cliponaxis=False,
        hovertemplate="Grade %{x}<br>Borrowers: %{y:,}<extra></extra>",
    )

    fig_grade.update_layout(
        autosize=True,
        height=380,
        margin=dict(l=65, r=25, t=65, b=55),
        title=dict(
            x=0.02,
            xanchor="left",
            font=dict(size=16),
        ),
        xaxis=dict(title="Loan grade"),
        yaxis=dict(
            title="Number of borrowers",
            automargin=True,
            gridcolor="#e8edf5",
        ),
        font=dict(family="Arial, sans-serif", size=11),
    )

    grade_chart = pio.to_html(
        fig_grade,
        full_html=False,
        include_plotlyjs=False,
        config={"displayModeBar": False, "responsive": True},
    )

    return risk_chart, default_chart, grade_chart


def generate_ai_explanation(result, form_values):
    """Ask Gemini to explain the rule-based risk score."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return (
            "Gemini is not connected yet. Add GEMINI_API_KEY to your .env file. "
            "The rule-based score is still available."
        )

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

        prompt = f"""
You are explaining a student credit-risk demo to a non-technical audience.
Explain the result in 3-5 short bullet points.

This is a simple educational rule-based scoring system, not a trained
machine-learning prediction or a validated financial model.
Do not recommend loan approval or rejection. Do not invent facts.

Provided details:
- Score: {result['risk_score']} out of 100
- Category: {result['risk_category']}
- Loan grade: {form_values['loan_grade']}
- Previous default recorded: {form_values['previous_default']}
- Loan-to-income ratio: {form_values['loan_percent_income'] * 100:.1f}%
- Interest rate: {form_values['loan_int_rate']:.2f}%
- Rule-based risk factors: {result['risk_factors'] or 'No high-risk factors flagged by the rules'}

Explain the result in simple language.
"""

        response = client.interactions.create(
            model=model,
            input=prompt
        )

        if getattr(response, "output_text", None):
            return response.output_text.strip()

        return "Gemini returned no text. Please try again."

    except Exception as exc:
        print(f"Gemini error: {exc}")
        return (
            "Gemini could not generate an explanation. Check your API key, "
            "model name, internet connection, and API quota. "
            "The rule-based score is still available. "
            f"(Technical detail: {type(exc).__name__})"
        )

@app.route("/", methods=["GET", "POST"])
def index():
    init_db()
    df = load_results()
    risk_chart = default_chart = grade_chart = None
    stats = {}
    if df is not None:
        risk_chart, default_chart, grade_chart = build_charts(df)
        stats = {
            "borrowers": len(df),
            "default_rate": float(df["loan_status"].mean() * 100),
            "average_loan": float(df["loan_amnt"].mean()) if "loan_amnt" in df.columns else 0,
            "high_risk": int((df["risk_category"] == "High Risk").sum()),
            "high_risk_share": float((df["risk_category"] == "High Risk").mean() * 100),
        }

    form_values = {
        "loan_grade": request.form.get("loan_grade", "C"),
        "previous_default": request.form.get("previous_default", "N"),
        "loan_percent_income": request.form.get("loan_percent_income", "0.20"),
        "loan_int_rate": request.form.get("loan_int_rate", "12.0"),
    }
    assessment = None
    ai_explanation = None

    if request.method == "POST":
        try:
            grade = form_values["loan_grade"].upper()
            previous_default = form_values["previous_default"].upper()
            ratio = float(form_values["loan_percent_income"])
            interest = float(form_values["loan_int_rate"])
            if grade not in list("ABCDEFG"):
                raise ValueError("Choose a loan grade from A to G.")
            if previous_default not in ("Y", "N"):
                raise ValueError("Previous default must be Y or N.")
            if not 0 <= ratio <= 1:
                raise ValueError("Enter loan-to-income ratio as a decimal from 0 to 1. Example: 0.20 means 20%.")
            if not 0 <= interest <= 100:
                raise ValueError("Interest rate must be between 0 and 100.")
            form_values = {
                "loan_grade": grade,
                "previous_default": previous_default,
                "loan_percent_income": ratio,
                "loan_int_rate": interest,
            }
            assessment = calculate_risk({
                "loan_grade": grade,
                "cb_person_default_on_file": previous_default,
                "loan_percent_income": ratio,
                "loan_int_rate": interest,
            })
            if request.form.get("action") == "explain":
                ai_explanation = generate_ai_explanation(assessment, form_values)
            else:
                save_assessment(form_values, assessment)
                flash("Borrower assessment calculated and saved to local history.", "success")
        except (ValueError, TypeError) as exc:
            flash(str(exc), "error")

    return render_template(
        "index.html",
        stats=stats,
        risk_chart=risk_chart,
        default_chart=default_chart,
        grade_chart=grade_chart,
        form_values=form_values,
        assessment=assessment,
        ai_explanation=ai_explanation,
        history=get_recent_history(),
        dataset_ready=df is not None,
    )


if __name__ == "__main__":
    init_db()
    # Local development only. Do not expose this debug server to the public internet.
    app.run(debug=True)
