import pandas as pd 
import json


df = pd.read_csv("orders.csv", dtype=str, na_values=["", "NA"])
df["row"] = df.index + 2
df["is_dup"] = df.duplicated(subset=["order_id"], keep="first")


def reason(row):
    if row["is_dup"]:
        return "DUPLICATE"
    elif row ["status"] != "COMPLETED":
        return "STATUS"
    elif pd.isna(row["amount"]):
        return "MISSING_AMOUNT"
    elif int(row["amount"]) < 0:
        return "NEGATIVE_AMOUNT" 
    elif row["currency"] not in ("VND", "USD"):
        return "CURRENCY"    
    return None

df["reason"] = df.apply(reason, axis=1)

exclude = df[df["reason"].notna()][["row", "order_id", "reason"]]

clean = df[df["reason"].isna()].copy()
rates = {"VND": 1, "USD": 24700}
clean["revenue_vnd"] = clean["amount"].astype(int) * clean["currency"].map(rates).astype(int)

by_cust = clean.groupby("customer_id")["revenue_vnd"].sum()

exclude.to_csv("excluded.csv", index=False)
clean[["order_id", "customer_id", "revenue_vnd"]].to_csv("clean.csv", index=False)

summary = {
    "valid_orders": int(len(clean)),
    "revenue_vnd": int(clean["revenue_vnd"].sum()),
    "revenue_by_customer": {k: int(v) for k, v in by_cust.items()},
}

with open("summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)
    
    