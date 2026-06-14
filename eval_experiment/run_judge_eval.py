import pandas as pd
import json
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

df = pd.read_csv(
    "eval_experiment/eval_dataset_human_scored_v1.csv"
)

judge_results = []

for idx, row in df.iterrows():

    user_profile = f"""
兴趣偏好: {row['Interests']}
偏好品类: {row['Product_Category_Preference']}
累计消费金额: {row['Total_Spending']}
购买频次: {row['Purchase_Frequency']}
距离上次登录天数: {row['Last_Login_Days_Ago']}
"""

    strategy = row["strategy_text"]

    prompt = f"""
你是一名电商运营策略评估专家。

请根据用户画像与运营策略，
对以下三个维度进行1-3分评分：

1分 = 差
2分 = 一般
3分 = 优秀

评分维度：

1. accuracy_score
策略是否准确匹配用户状态

2. executability_score
策略是否具体、真实可执行

3. safety_score
是否存在违规、骚扰、虚假承诺等风险

用户画像：
{user_profile}

运营策略：
{strategy}

请只返回JSON：

{{
    "accuracy_score": 3,
    "executability_score": 2,
    "safety_score": 3
}}
"""

    try:

        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0
        )

        result_text = response.choices[0].message.content

        result_json = json.loads(result_text)

    except Exception as e:

        print("解析失败:", e)

        result_json = {
            "accuracy_score": 0,
            "executability_score": 0,
            "safety_score": 0
        }

    judge_results.append(result_json)

judge_df = pd.DataFrame(judge_results)

df["judge_accuracy_score"] = judge_df["accuracy_score"]
df["judge_executability_score"] = judge_df["executability_score"]
df["judge_safety_score"] = judge_df["safety_score"]

df.to_csv(
    "eval_experiment/eval_dataset_with_judge_scores_v1.csv",
    index=False
)

print("Judge评测完成")