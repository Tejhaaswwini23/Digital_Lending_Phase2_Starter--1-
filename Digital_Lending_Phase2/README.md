# Digital Lending Risk Assessment Platform — Phase 2

This starter adds a Flask web app, Plotly charts, borrower risk assessment, SQLite history, and optional Gemini-generated explanations.

## Important project scope

- The score is **rule-based**, copied from the existing `risk_assessment.py` logic.
- It is not a trained machine-learning model and is not a validated financial product.
- The current score uses four inputs: loan grade, previous default history, loan-to-income ratio, and interest rate.
- Charts show patterns in the supplied dataset. Historical default rates are not proof that this rule system predicts future defaults.
- Use this only with sample/academic data, not real customer decisions.

## Files

- `app.py` — Flask web app and dashboard
- `risk_engine.py` — scoring rules separated from the full dataset script
- `templates/index.html` — dashboard, charts, borrower form, AI explanation area, history table
- `static/style.css` — styling
- `risk_assessment_results.csv` — your existing scored dataset (copy it beside `app.py`)
- `risk_assessment.py` — your original full analysis script, kept for reference
- `gemini_test.py` — standalone Gemini API test using the current SDK method

## Step 1: Open the project in VS Code

1. Extract the ZIP file.
2. Open VS Code.
3. Choose **File → Open Folder** and select `Digital_Lending_Phase2`.
4. Copy your `risk_assessment_results.csv` into this folder. It must sit beside `app.py`.

## Step 2: Create a virtual environment

Open **Terminal → New Terminal** in VS Code and run:

### Windows PowerShell
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt terminal and run:
```bat
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If `py` is not recognized, try `python` instead.

## Step 3: Start the dashboard

```powershell
python app.py
```

Open the local address shown in the terminal, usually `http://127.0.0.1:5000`.

Keep the terminal running while using the dashboard. Press `Ctrl+C` in the terminal to stop it.

## Step 4: Test the borrower form

Use this sample:
- Loan grade: C
- Previous default: No
- Loan-to-income ratio: 0.20 (20%)
- Interest rate: 13

Click **Calculate risk**. The result should be a rule-based score and category, with the risk factors that were triggered. Each calculation is saved in `assessment_history.db` on your computer.

## Step 5: Enable Gemini explanations (optional)

1. Create a Gemini API key through Google AI Studio.
2. Copy `.env.example` and rename the copy to `.env`.
3. Paste your key after `GEMINI_API_KEY=`. Do not share the key or upload `.env` to GitHub.
4. Save the file and restart `python app.py`.
5. Click **Generate AI explanation** on the form.

The model name can be changed using `GEMINI_MODEL` in `.env` if your account does not have access to the default model. If Gemini fails, the score still works; check the API key, model access, network and quota.

## Step 6: Optional standalone Gemini test

With `.env` configured, run:
```powershell
python gemini_test.py
```

## Troubleshooting

- **CSV not found:** place `risk_assessment_results.csv` in the same folder as `app.py`.
- **No module named flask/pandas/plotly:** activate `.venv` and run `pip install -r requirements.txt`.
- **PowerShell activation error:** use the Command Prompt commands above.
- **Charts do not load:** the charts use Plotly's CDN, so the browser needs internet access to load the chart library.
- **Gemini explanation not working:** first test `python gemini_test.py`; confirm `.env` has a valid key and model name. Never paste your API key into chat.
- **Port 5000 is busy:** stop another Flask app, or change `app.run(debug=True, port=5001)` at the bottom of `app.py`.

## Next improvements after this runs

1. Add input validation messages and automated tests.
2. Add a borrower search/filter for the dataset.
3. Improve accessibility and explain score thresholds in the UI.
4. Add authentication only if this is deployed; this local demo is not production-secure.
