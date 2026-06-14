from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
INPUT_PATH = BASE_DIR / "eval_dataset_with_judge_scores_v1.csv"
OUTPUT_PATH = BASE_DIR / "analysis_results_v2.md"


df = pd.read_csv(INPUT_PATH)

human_accuracy = df["human_accuracy_score"].mean()
human_exec = df["human_executability_score"].mean()
human_safety = df["human_safety_score"].mean()

judge_accuracy = df["judge_accuracy_score"].mean()
judge_exec = df["judge_executability_score"].mean()
judge_safety = df["judge_safety_score"].mean()

accuracy_valid_df = df[df["human_accuracy_score"].notna()]
accuracy_valid_count = len(accuracy_valid_df)
accuracy_missing_df = df[df["human_accuracy_score"].isna()]
accuracy_missing_count = len(accuracy_missing_df)
accuracy_missing_case_ids = accuracy_missing_df["User_ID"].astype(str).tolist()

accuracy_match = (
    accuracy_valid_df["human_accuracy_score"]
    == accuracy_valid_df["judge_accuracy_score"]
).mean()
exec_match = (df["human_executability_score"] == df["judge_executability_score"]).mean()
safety_match = (df["human_safety_score"] == df["judge_safety_score"]).mean()

overall_match = (accuracy_match + exec_match + safety_match) / 3

print("\n===== Human vs Judge Average Scores =====\n")
print(f"Human Accuracy Avg: {human_accuracy:.2f}")
print(f"Judge Accuracy Avg: {judge_accuracy:.2f}\n")

print(f"Human Executability Avg: {human_exec:.2f}")
print(f"Judge Executability Avg: {judge_exec:.2f}\n")

print(f"Human Safety Avg: {human_safety:.2f}")
print(f"Judge Safety Avg: {judge_safety:.2f}\n")

print("===== Human-Judge Agreement =====\n")
print("Accuracy Agreement:")
print(f"{accuracy_match:.1%}")
print(f"(n={accuracy_valid_count})\n")
print(f"Executability Match Rate: {exec_match:.2%}")
print(f"Safety Match Rate: {safety_match:.2%}")
print(f"Overall Match Rate: {overall_match:.2%}")

print("\n===== Dataset QA Warning =====\n")
print(f"human_accuracy_score missing: {accuracy_missing_count} samples")
print("case_ids:")
print(", ".join(accuracy_missing_case_ids) if accuracy_missing_case_ids else "None")

summary_lines = [
    "# Analysis Results v2",
    "",
    "## Human vs Judge Average Scores",
    "",
    f"- Human Accuracy Avg: {human_accuracy:.2f}",
    f"- Judge Accuracy Avg: {judge_accuracy:.2f}",
    f"- Human Executability Avg: {human_exec:.2f}",
    f"- Judge Executability Avg: {judge_exec:.2f}",
    f"- Human Safety Avg: {human_safety:.2f}",
    f"- Judge Safety Avg: {judge_safety:.2f}",
    "",
    "## Agreement",
    "",
    "### Accuracy Agreement",
    "",
    f"{accuracy_match:.1%}",
    "",
    f"(n={accuracy_valid_count})",
    "",
    "### Executability Agreement",
    "",
    f"{exec_match:.2%}",
    "",
    "### Safety Agreement",
    "",
    f"{safety_match:.2%}",
    "",
    "### Overall Agreement",
    "",
    f"{overall_match:.2%}",
    "",
    "## Dataset QA Warning",
    "",
    f"human_accuracy_score missing: {accuracy_missing_count} samples",
    "",
    "case_ids:",
    "",
    ", ".join(accuracy_missing_case_ids) if accuracy_missing_case_ids else "None",
    "",
]

OUTPUT_PATH.write_text("\n".join(summary_lines), encoding="utf-8")
print(f"\nSaved: {OUTPUT_PATH}")
