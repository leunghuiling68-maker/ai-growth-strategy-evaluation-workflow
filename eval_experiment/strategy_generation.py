import pandas as pd


INPUT_PATH = "eval_dataset_v1.csv"
OUTPUT_PATH = "eval_dataset_with_strategy_v1.csv"


def build_user_profile(row):
    return f"""
用户ID：{row.get('User_ID', 'Unknown')}
兴趣偏好：{row.get('Interests', 'Unknown')}
偏好品类：{row.get('Product_Category_Preference', 'Unknown')}
是否订阅邮件：{row.get('Newsletter_Subscription', 'Unknown')}
累计消费金额：{row.get('Total_Spending', 'Unknown')}
购买频次：{row.get('Purchase_Frequency', 'Unknown')}
距离上次登录天数：{row.get('Last_Login_Days_Ago', 'Unknown')}
浏览页面数：{row.get('Pages_Viewed', 'Unknown')}
""".strip()


def generate_strategy(row):
    spending = row.get("Total_Spending", 0)
    frequency = row.get("Purchase_Frequency", 0)
    login_days = row.get("Last_Login_Days_Ago", 0)
    category = row.get("Product_Category_Preference", "相关品类")
    newsletter = row.get("Newsletter_Subscription", "Unknown")

    try:
        spending = float(spending)
        frequency = float(frequency)
        login_days = float(login_days)
    except Exception:
        return "用户画像存在异常字段，建议先进入人工复核流程，暂不自动触达，避免错误营销。"

    if login_days >= 180:
        return (
            f"该用户已长期未登录，存在高流失风险。建议先通过低频唤醒方式触达，"
            f"推送与{category}相关的回归专属活动，并设置小额无门槛券作为召回激励。"
            f"触达频率建议控制在每周1次以内，避免过度打扰。"
        )

    if login_days > 30 and spending >= 500:
        return (
            f"该用户历史消费较高但近期不活跃，属于高价值流失风险用户。"
            f"建议推送{category}品类的会员专属优惠或限时权益，突出老用户回归福利。"
            f"可设置中等力度优惠券，并在文案中强调专属感和限时性。"
        )

    if login_days > 30:
        return (
            f"该用户近期活跃度下降，存在典型流失风险。"
            f"建议发送轻量级召回信息，推荐其过往偏好的{category}商品，"
            f"并搭配小额优惠券或满减活动，提高重新访问概率。"
        )

    if frequency == 0 or spending == 0:
        return (
            f"该用户暂无明显购买行为，建议作为新用户或低转化用户处理。"
            f"可以推送{category}品类的新手优惠、爆款推荐或首单权益，"
            f"目标是引导完成首次购买，而不是直接进行高成本召回。"
        )

    if login_days <= 7:
        return (
            f"该用户近期仍保持活跃，当前流失风险较低。"
            f"建议继续推荐与{category}相关的商品内容，优先使用低成本触达方式，"
            f"如站内消息或个性化推荐，不建议投放高额优惠券。"
        )

    if newsletter == "Yes":
        return (
            f"该用户订阅了邮件通知，可通过邮件推送{category}相关活动。"
            f"建议采用内容推荐加轻量优惠的方式，提高复购率，同时控制触达频率。"
        )

    return (
        f"该用户当前状态较为普通，建议根据其{category}偏好进行常规个性化推荐，"
        f"并观察后续登录、浏览和购买行为，再决定是否进入召回策略。"
    )


def main():
    df = pd.read_csv(INPUT_PATH)

    df["user_profile_text"] = df.apply(build_user_profile, axis=1)
    df["strategy_text"] = df.apply(generate_strategy, axis=1)

    df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")

    print("策略生成完成")
    print(f"输出文件：{OUTPUT_PATH}")
    print(f"样本数量：{len(df)}")
    print(df[["strategy_text"]].head())


if __name__ == "__main__":
    main()