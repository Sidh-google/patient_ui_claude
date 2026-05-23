"""Unit tests for patient health categorisation logic."""

import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from analyser import categorize_patient, analyze_patients, HEALTHY, AT_RISK, CRITICAL


class TestCategorizePatientHealthy(unittest.TestCase):
    """All metrics in the healthy range → Healthy."""

    def test_all_metrics_normal(self):
        self.assertEqual(categorize_patient(22.5, 115, 90), HEALTHY)

    def test_bmi_lower_bound(self):
        # BMI exactly 18.5 is the lowest healthy value
        self.assertEqual(categorize_patient(18.5, 115, 90), HEALTHY)

    def test_bmi_upper_bound(self):
        # BMI just below 25.0 is still healthy
        self.assertEqual(categorize_patient(24.9, 115, 90), HEALTHY)

    def test_bp_upper_bound(self):
        # BP 119 is the last healthy value
        self.assertEqual(categorize_patient(22.5, 119, 90), HEALTHY)

    def test_glucose_upper_bound(self):
        # Glucose 99 is the last healthy value
        self.assertEqual(categorize_patient(22.5, 115, 99), HEALTHY)

    def test_all_metrics_at_healthy_ceiling(self):
        self.assertEqual(categorize_patient(24.9, 119, 99), HEALTHY)


class TestCategorizePatientAtRisk(unittest.TestCase):
    """Any single metric in the at-risk range → At Risk (no critical flags)."""

    def test_bmi_overweight_lower_bound(self):
        # BMI exactly 25.0 enters the at-risk band
        self.assertEqual(categorize_patient(25.0, 115, 90), AT_RISK)

    def test_bmi_overweight_mid(self):
        self.assertEqual(categorize_patient(27.3, 115, 90), AT_RISK)

    def test_bmi_overweight_upper_bound(self):
        # BMI 29.9 is still at-risk (not yet critical)
        self.assertEqual(categorize_patient(29.9, 115, 90), AT_RISK)

    def test_bp_elevated_lower_bound(self):
        # BP exactly 120 enters the at-risk band
        self.assertEqual(categorize_patient(22.5, 120, 90), AT_RISK)

    def test_bp_elevated_mid(self):
        self.assertEqual(categorize_patient(22.5, 130, 90), AT_RISK)

    def test_bp_elevated_upper_bound(self):
        # BP 139 is still at-risk (not yet critical)
        self.assertEqual(categorize_patient(22.5, 139, 90), AT_RISK)

    def test_glucose_prediabetic_lower_bound(self):
        # Glucose exactly 100 enters the at-risk band
        self.assertEqual(categorize_patient(22.5, 115, 100), AT_RISK)

    def test_glucose_prediabetic_mid(self):
        self.assertEqual(categorize_patient(22.5, 115, 110), AT_RISK)

    def test_glucose_prediabetic_upper_bound(self):
        # Glucose 125 is still at-risk (not yet critical)
        self.assertEqual(categorize_patient(22.5, 115, 125), AT_RISK)

    def test_multiple_atrisk_flags_stays_atrisk(self):
        # Two at-risk flags but no critical flag → still At Risk
        self.assertEqual(categorize_patient(27.0, 130, 110), AT_RISK)

    def test_all_three_atrisk_flags_stays_atrisk(self):
        self.assertEqual(categorize_patient(27.0, 130, 110), AT_RISK)


class TestCategorizePatientCritical(unittest.TestCase):
    """Any single critical metric → Critical, regardless of other values."""

    def test_bmi_obese(self):
        # BMI exactly 30.0 is critical
        self.assertEqual(categorize_patient(30.0, 115, 90), CRITICAL)

    def test_bmi_severely_obese(self):
        self.assertEqual(categorize_patient(35.0, 115, 90), CRITICAL)

    def test_bmi_underweight(self):
        # BMI below 18.5 is critical
        self.assertEqual(categorize_patient(17.5, 115, 90), CRITICAL)

    def test_bmi_severely_underweight(self):
        self.assertEqual(categorize_patient(14.0, 115, 90), CRITICAL)

    def test_bp_hypertensive(self):
        # BP exactly 140 is critical
        self.assertEqual(categorize_patient(22.5, 140, 90), CRITICAL)

    def test_bp_severely_hypertensive(self):
        self.assertEqual(categorize_patient(22.5, 180, 90), CRITICAL)

    def test_glucose_diabetic(self):
        # Glucose exactly 126 is critical
        self.assertEqual(categorize_patient(22.5, 115, 126), CRITICAL)

    def test_glucose_severely_diabetic(self):
        self.assertEqual(categorize_patient(22.5, 115, 200), CRITICAL)

    def test_critical_overrides_healthy_other_metrics(self):
        # Even if BP and glucose are healthy, one critical BMI makes Critical
        self.assertEqual(categorize_patient(31.0, 115, 90), CRITICAL)

    def test_critical_overrides_atrisk_other_metrics(self):
        # Critical BP combined with at-risk BMI and glucose → still Critical
        self.assertEqual(categorize_patient(27.0, 145, 110), CRITICAL)

    def test_all_metrics_critical(self):
        self.assertEqual(categorize_patient(31.0, 145, 132), CRITICAL)


class TestAnalyzePatients(unittest.TestCase):
    """analyze_patients() should annotate each patient dict correctly."""

    def test_adds_category_key(self):
        patients = [{"name": "Alice", "bmi": 22.5, "blood_pressure": 115, "glucose": 90}]
        result = analyze_patients(patients)
        self.assertIn("category", result[0])

    def test_returns_same_list(self):
        patients = [{"name": "Alice", "bmi": 22.5, "blood_pressure": 115, "glucose": 90}]
        result = analyze_patients(patients)
        self.assertIs(result, patients)

    def test_multiple_patients_correct_categories(self):
        patients = [
            {"name": "Alice", "bmi": 22.5, "blood_pressure": 115, "glucose": 90},
            {"name": "Bob",   "bmi": 27.3, "blood_pressure": 130, "glucose": 105},
            {"name": "Carol", "bmi": 31.0, "blood_pressure": 145, "glucose": 132},
        ]
        result = analyze_patients(patients)
        self.assertEqual(result[0]["category"], HEALTHY)
        self.assertEqual(result[1]["category"], AT_RISK)
        self.assertEqual(result[2]["category"], CRITICAL)

    def test_empty_list(self):
        self.assertEqual(analyze_patients([]), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
