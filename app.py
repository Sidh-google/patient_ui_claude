"""Flask dashboard for the patient health analyser."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, render_template, request, redirect, url_for, session
from analyser import categorize_patient

app = Flask(__name__)
app.secret_key = "ph-analyser-secret"

CATEGORY_COLORS = {
    "Healthy":  "healthy",
    "At Risk":  "atrisk",
    "Critical": "critical",
}


@app.route("/", methods=["GET"])
def index():
    patients = session.get("patients", [])
    counts = {"Healthy": 0, "At Risk": 0, "Critical": 0}
    for p in patients:
        counts[p["category"]] = counts.get(p["category"], 0) + 1
    return render_template("index.html", patients=patients, counts=counts,
                           colors=CATEGORY_COLORS, result=None)


@app.route("/analyze", methods=["POST"])
def analyze():
    name = request.form.get("name", "").strip() or "Patient"
    try:
        bmi = float(request.form["bmi"])
        bp  = float(request.form["blood_pressure"])
        glc = float(request.form["glucose"])
    except (ValueError, KeyError):
        return redirect(url_for("index"))

    category = categorize_patient(bmi, bp, glc)
    patient = {"name": name, "bmi": bmi, "blood_pressure": bp,
               "glucose": glc, "category": category}

    patients = session.get("patients", [])
    patients.append(patient)
    session["patients"] = patients

    counts = {"Healthy": 0, "At Risk": 0, "Critical": 0}
    for p in patients:
        counts[p["category"]] = counts.get(p["category"], 0) + 1

    return render_template("index.html", patients=patients, counts=counts,
                           colors=CATEGORY_COLORS, result=patient)


@app.route("/reset", methods=["POST"])
def reset():
    session.pop("patients", None)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
