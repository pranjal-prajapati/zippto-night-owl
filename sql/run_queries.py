import pandas as pd
import sqlite3

conn = sqlite3.connect("data/processed/zippto.db")

with open("sql/12_business_questions.sql", "r") as file:
    queries = file.read().split(";")

headings = [
    "Q1: Total Delivered Orders",
    "Q2: City-wise Net GMV",
    "Q3: Night Order Share",
    "Q4: Average Order Value",
    "Q5: On-Time Delivery",
    "Q6: Night Stores and Calendar Nights",
    "Q6: Revenue and Operating Costs",
    "Q6: Contribution Margin per Order",
    "Q7: City-wise Night Contribution Margin",
    "Q8: Night Customer Repeat Rate",
    "Q9: Refund Rate",
    "Q10: Duplicate Records",
    "Q11: UTC Timestamp Records",
    "Q12: Experiment Performance",
    "Q12: Experiment Lift"
]

i = 0

with open("sql/query_results.txt", "w", encoding="utf-8") as output:
    for query in queries:
        if query.strip():
            result = pd.read_sql_query(query, conn)

            heading = "\n--- " + headings[i] + " ---"

            print(heading)
            print(result.to_string(index=False))
            print()

            output.write(heading + "\n\n")
            output.write(query.strip() + "\n\n")
            output.write(result.to_string(index=False) + "\n\n")

            i += 1

conn.close()

print("SQL results exported successfully")