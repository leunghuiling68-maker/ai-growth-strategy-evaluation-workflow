# ==============================
# Import Libraries
# ==============================

import pandas as pd
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
# Import Agent Tools
from tools import (
    classify_user,
    summarize_segments,
    analyze_user_preferences,
    diagnose_risks,
    generate_kpi_tracking_plan,
    recommend_strategy,
    generate_operation_report,
    build_llm_prompt,
    simulate_ab_test,
)


# ==============================
# Load Dataset
# ==============================

df = pd.read_csv("user_personalized_features.csv")


# ==============================
# User Segmentation
# ==============================

df["User_Segment"] = df.apply(classify_user, axis=1)

print("\n========== User Segment Distribution ==========\n")

segment_counts = summarize_segments(df)
preferences = analyze_user_preferences(df)
print(segment_counts)
print("\n========== User Preference Analysis ==========\n")

print(preferences)

# ==============================
# Risk Diagnosis
# ==============================

print("\n========== AI Diagnosis Report ==========\n")

insights = diagnose_risks(segment_counts)

for insight in insights:
    print("-", insight)


# ==============================
# KPI Tracking Example
# ==============================

print("\n========== KPI Tracking Example ==========\n")

tracking_metrics = generate_kpi_tracking_plan("High-potential User")

print("Target Segment: High-potential User")
print("Tracking Metrics:")

for metric in tracking_metrics:
    print("-", metric)
# ==============================

     # ==============================
# Strategy Recommendation Example
# ==============================

print("\n========== Strategy Recommendation Example ==========\n")

# ==============================
# Agent Decision Logic
# ==============================

if segment_counts.get("High-value Churn-risk User", 0) > 100:

    target_segment = "High-value Churn-risk User"


elif segment_counts.get("High-potential User", 0) > 50:

    target_segment = "High-potential User"


elif segment_counts.get("Silent User", 0) > 30:

    target_segment = "Silent User"


else:

    target_segment = "Normal User"
 # ==============================
# ==============================
# Strategy Recommendation
# ==============================

print("\n========== Strategy Recommendation ==========\n")

strategies = recommend_strategy(target_segment)

print("Target Segment:", target_segment)
print("Recommended Strategies:")

for strategy in strategies:
    print("-", strategy)


# ==============================
# Generate Structured Operation Report
# ==============================

print("\n========== Structured Agent Report ==========\n")

tracking_metrics = generate_kpi_tracking_plan(target_segment)
ab_test_result = simulate_ab_test(target_segment)

print("\n========== A/B Test Simulation ==========\n")
print(ab_test_result)
report = generate_operation_report(
    target_segment,
    insights,
    strategies,
    tracking_metrics,
    preferences,
    ab_test_result
)

print(report)
# ==============================
# DeepSeek LLM Integration
# ==============================

print("\n========== DeepSeek LLM Output ==========\n")

# Build Prompt
llm_prompt = build_llm_prompt(report)

# Initialize DeepSeek Client
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

# LLM Request
response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {
            "role": "system",
            "content": "You are a senior AI-powered e-commerce growth strategist."
        },
        {
            "role": "user",
            "content": llm_prompt
        }
    ],
    temperature=0.3
)

# Print LLM Response
print(response.choices[0].message.content)