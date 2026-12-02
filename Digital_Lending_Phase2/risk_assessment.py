import pandas as pd
import numpy as np

# -----------------------------------
# 1. LOAD DATASET
# -----------------------------------

df = pd.read_csv("credit_risk_dataset.csv")

print("Original Dataset Shape:")
print(df.shape)


# -----------------------------------
# 2. CHECK DUPLICATES
# -----------------------------------

duplicate_count = df.duplicated().sum()

print("\nDuplicate Rows:")
print(duplicate_count)


# -----------------------------------
# 3. REMOVE DUPLICATES
# -----------------------------------

df = df.drop_duplicates()

print("\nShape After Removing Duplicates:")
print(df.shape)


# -----------------------------------
# 4. CHECK MISSING VALUES
# -----------------------------------

print("\nMissing Values Before Cleaning:")
print(df.isnull().sum())


# -----------------------------------
# 5. FILL MISSING VALUES
# -----------------------------------

# Fill missing employment length with median
df["person_emp_length"] = df["person_emp_length"].fillna(
    df["person_emp_length"].median()
)

# Fill missing interest rate with median
df["loan_int_rate"] = df["loan_int_rate"].fillna(
    df["loan_int_rate"].median()
)


# -----------------------------------
# 6. CHECK MISSING VALUES AGAIN
# -----------------------------------

print("\nMissing Values After Cleaning:")
print(df.isnull().sum())


# -----------------------------------
# 7. CHECK BASIC STATISTICS
# -----------------------------------

print("\nBasic Statistics:")
print(df.describe())


# -----------------------------------
# 8. SAVE CLEAN DATASET
# -----------------------------------

df.to_csv("cleaned_credit_risk_dataset.csv", index=False)

print("\nCleaned dataset saved successfully!")
# Check unusual values

print("\nBorrowers with age above 100:")
print(df[df["person_age"] > 100][
    ["person_age", "person_income"]
])

print("\nBorrowers with employment length above 50:")
print(df[df["person_emp_length"] > 50][
    ["person_age", "person_emp_length", "person_income"]
])

print("\nNumber of borrowers with age above 100:")
print((df["person_age"] > 100).sum())

print("\nNumber of borrowers with employment length above 50:")
print((df["person_emp_length"] > 50).sum())
# -----------------------------------
# 9. REMOVE UNREALISTIC VALUES
# -----------------------------------

# Remove borrowers with unrealistic age
df = df[df["person_age"] <= 100]

# Remove unrealistic employment length
df = df[df["person_emp_length"] <= 50]

print("\nShape After Removing Unrealistic Values:")
print(df.shape)

print("\nFinal Missing Values:")
print(df.isnull().sum())

# Save final cleaned dataset
df.to_csv("cleaned_credit_risk_dataset.csv", index=False)

print("\nFinal cleaned dataset saved successfully!")
# -----------------------------------
# CREDIT ANALYTICS
# -----------------------------------

print("\n===================================")
print("        CREDIT ANALYTICS")
print("===================================")

# 1. Overall default rate
default_rate = df["loan_status"].mean() * 100

print("\n1. Overall Default Rate:")
print(f"{default_rate:.2f}%")

# 2. Average income
print("\n2. Average Annual Income:")
print(f"{df['person_income'].mean():.2f}")

# 3. Average loan amount
print("\n3. Average Loan Amount:")
print(f"{df['loan_amnt'].mean():.2f}")

# 4. Average loan-to-income percentage
print("\n4. Average Loan-to-Income Percentage:")
print(f"{df['loan_percent_income'].mean() * 100:.2f}%")

# 5. Average interest rate
print("\n5. Average Interest Rate:")
print(f"{df['loan_int_rate'].mean():.2f}%")

# 6. Average credit history length
print("\n6. Average Credit History Length:")
print(f"{df['cb_person_cred_hist_length'].mean():.2f} years")

# 7. Previous default distribution
print("\n7. Previous Default History:")
print(df["cb_person_default_on_file"].value_counts())

# 8. Loan grade distribution
print("\n8. Loan Grade Distribution:")
print(df["loan_grade"].value_counts().sort_index())

# 9. Current loan status
print("\n9. Loan Status:")
print(df["loan_status"].value_counts())

print("\n===================================")
print("Credit Analytics Completed!")
print("===================================")
# -----------------------------------
# RISK FACTOR ANALYSIS
# -----------------------------------

print("\n===================================")
print("       RISK FACTOR ANALYSIS")
print("===================================")

# 1. Default rate by loan grade
grade_default = df.groupby("loan_grade")["loan_status"].mean() * 100

print("\n1. Default Rate by Loan Grade:")
print(grade_default.round(2))


# 2. Default rate by previous default history
history_default = df.groupby("cb_person_default_on_file")["loan_status"].mean() * 100

print("\n2. Default Rate by Previous Default History:")
print(history_default.round(2))


# 3. Create loan-to-income risk bands
df["loan_income_band"] = pd.cut(
    df["loan_percent_income"],
    bins=[0, 0.10, 0.20, 0.30, 0.40, 1.0],
    labels=["0-10%", "10-20%", "20-30%", "30-40%", "40%+"]
)

income_default = df.groupby(
    "loan_income_band",
    observed=True
)["loan_status"].mean() * 100

print("\n3. Default Rate by Loan-to-Income:")
print(income_default.round(2))


# 4. Default rate by interest-rate bands
df["interest_band"] = pd.cut(
    df["loan_int_rate"],
    bins=[0, 8, 12, 16, 20, 30],
    labels=["0-8%", "8-12%", "12-16%", "16-20%", "20%+"]
)

interest_default = df.groupby(
    "interest_band",
    observed=True
)["loan_status"].mean() * 100

print("\n4. Default Rate by Interest Rate:")
print(interest_default.round(2))


print("\n===================================")
print("Risk Factor Analysis Completed!")
print("===================================")
# -----------------------------------
# RISK ASSESSMENT ENGINE
# -----------------------------------

print("\n===================================")
print("       RISK ASSESSMENT ENGINE")
print("===================================")


def calculate_risk(row):

    risk_score = 0
    risk_factors = []

    # 1. Loan Grade
    grade_points = {
        "A": 5,
        "B": 10,
        "C": 20,
        "D": 35,
        "E": 40,
        "F": 45,
        "G": 50
    }

    grade_risk = grade_points.get(row["loan_grade"], 0)
    risk_score += grade_risk

    if grade_risk >= 35:
        risk_factors.append("Higher-risk loan grade")

    # 2. Previous Default History
    if row["cb_person_default_on_file"] == "Y":
        risk_score += 20
        risk_factors.append("Previous default history")

    # 3. Loan-to-Income Percentage
    loan_income = row["loan_percent_income"]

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

    # 4. Interest Rate
    interest = row["loan_int_rate"]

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

    # Limit score to 100
    risk_score = min(risk_score, 100)

    # Risk category
    if risk_score < 30:
        risk_category = "Low Risk"
    elif risk_score < 60:
        risk_category = "Medium Risk"
    else:
        risk_category = "High Risk"

    return pd.Series({
        "risk_score": risk_score,
        "risk_category": risk_category,
        "risk_factors": ", ".join(risk_factors)
    })


# Apply risk assessment
risk_results = df.apply(calculate_risk, axis=1)

df = pd.concat([df, risk_results], axis=1)


print("\nRisk Assessment Sample:")
print(
    df[
        [
            "loan_grade",
            "cb_person_default_on_file",
            "loan_percent_income",
            "loan_int_rate",
            "risk_score",
            "risk_category",
            "risk_factors"
        ]
    ].head(10)
)


print("\nRisk Category Distribution:")
print(df["risk_category"].value_counts())


print("\n===================================")
print("Risk Assessment Completed!")
print("===================================")
# -----------------------------------
# RISK SCORE VALIDATION
# -----------------------------------

print("\n===================================")
print("       RISK SCORE VALIDATION")
print("===================================")

# Default rate within each risk category
category_default = df.groupby(
    "risk_category",
    observed=True
)["loan_status"].mean() * 100

print("\nDefault Rate by Risk Category:")
print(category_default.round(2))


# Number of borrowers in each category
print("\nBorrowers in Each Risk Category:")
print(df["risk_category"].value_counts())


print("\n===================================")
print("Risk Score Validation Completed!")
print("===================================")
# -----------------------------------
# SAVE RISK ASSESSMENT RESULTS
# -----------------------------------

output_file = "risk_assessment_results.csv"

df.to_csv(output_file, index=False)

print("\nRisk assessment results saved successfully!")
print(f"File: {output_file}")
# TEST BORROWERS

sample_borrowers = [
    {
        "loan_grade": "A",
        "cb_person_default_on_file": "N",
        "loan_percent_income": 0.06,
        "loan_int_rate": 7
    },
    {
        "loan_grade": "C",
        "cb_person_default_on_file": "N",
        "loan_percent_income": 0.20,
        "loan_int_rate": 13
    },
    {
        "loan_grade": "D",
        "cb_person_default_on_file": "Y",
        "loan_percent_income": 0.40,
        "loan_int_rate": 18
    }
]

for i, borrower in enumerate(sample_borrowers, 1):
    result = calculate_risk(borrower)

    print("\nBorrower", i)
    print("Risk Score:", result["risk_score"])
    print("Risk Category:", result["risk_category"])
    print("Risk Factors:", result["risk_factors"])