import streamlit as st
import pandas as pd
from pathlib import Path
import sqlite3
import re

st.set_page_config(
    page_title="Zippto AI Data Assistant",
    page_icon="🌙",
    layout="wide"
)

base = Path(__file__).resolve().parent
data = base / "data" / "processed"
docs = base / "docs"

st.title("🌙 Zippto Night Owl")
st.subheader("Ask the Data - Business Assistant")

st.caption(
    "Explore business performance, profitability, "
    "experiments and demand forecasting."
)

st.sidebar.title("Project Information")
st.sidebar.write("Zippto Night Owl")
st.sidebar.write("Developed by Pranjal Prajapati")
st.sidebar.write("Data Analyst | India AI Open")

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []

st.sidebar.markdown("### Suggested Questions")

st.sidebar.markdown("""
- How many night orders were delivered?
- Which city has the highest demand?
- Is Night Owl profitable?
- What is the impact of free delivery?
- Show demand forecast
- Explain data cleaning
- What is the CFO recommendation?
- Show all SQL results
""")

if "messages" not in st.session_state:
    st.session_state.messages = []

sql_path = base / "sql" / "12_business_questions.sql"
db_path = data / "zippto.db"

sql_questions = {}

sql_text = sql_path.read_text(encoding="utf-8")

sections = re.split(r"-- Q(\d+):", sql_text)

for i in range(1, len(sections), 2):

    number = int(sections[i])

    query = sections[i + 1].split("\n", 1)[1].strip()

    sql_questions.setdefault(number, []).append(query)


def run_sql_question(number):

    results = []

    with sqlite3.connect(
        db_path.resolve().as_uri() + "?mode=ro",
        uri=True
    ) as conn:

        conn.execute("PRAGMA query_only = ON")

        for query in sql_questions[number]:

            if not query.lstrip().upper().startswith(
                ("SELECT", "WITH")
            ):
                raise ValueError("Only read-only queries allowed")

            result = pd.read_sql_query(query, conn)

            results.append(result.to_markdown(index=False))

            results.append(f"```sql\n{query}\n```")

    return "\n\n".join(results), None
def run_sql_question(number):
    results = []

    with sqlite3.connect(
        db_path.resolve().as_uri() + "?mode=ro",
        uri=True
    ) as conn:

        conn.execute("PRAGMA query_only = ON")

        for query in sql_questions[number]:

            if not query.lstrip().upper().startswith(
                ("SELECT", "WITH")
            ):
                raise ValueError("Only read-only queries allowed")

            result = pd.read_sql_query(query, conn)

            results.append(result.to_markdown(index=False))
            results.append(f"```sql\n{query}\n```")

    return "\n\n".join(results), None

def get_answer(question):

    q = question.lower()
    match = re.fullmatch(
        r"(?:sql\s+)?q(?:uestion)?\s*(\d+)\??",
        q.strip()
    )

    if match:
        number = int(match.group(1))

        if number in sql_questions:
            return run_sql_question(number)

        return "Please select Q1 to Q12.", None

    if "forecast" in q or "prediction" in q:
        df = pd.read_csv(data / "forecast_28_days.csv")
        return (
            "Here is the 28-day SARIMAX demand forecast.",
            df
        )

    elif "mape" in q or "rmse" in q:
        return (
            "Forecast validation: MAPE 4.04% "
            "and RMSE 29.02 orders.",
            pd.read_csv(data / "forecast_validation.csv")
        )

    elif "cleaning" in q or "timestamp" in q or "duplicate" in q:
        return (
            (docs / "data_cleaning_log.md").read_text(
                encoding="utf-8"
            ),
            None
        )

    elif "dictionary" in q or "columns" in q:
        return (
            (docs / "data_dictionary.md").read_text(
                encoding="utf-8"
            ),
            None
        )

    elif "ai judgment" in q or "ai assistance" in q:
        return (
            (docs / "ai_judgment_log.md").read_text(
                encoding="utf-8"
            ),
            None
        )

    elif "recommendation" in q or "cfo" in q:
        return (
            "Recommendation: Hold and Optimize. "
            "Night demand is meaningful, but profitability "
            "is negative after fixed operating costs. "
            "Prioritize Bengaluru and avoid blanket "
            "free-delivery expansion.",
            None
        )

    elif "novelty" in q or "weekly experiment" in q:
        return (
            "Weekly free-delivery experiment performance:",
            pd.read_csv(data / "ab_weekly_novelty.csv")
        )

    elif "segment" in q:
        return (
            "Experiment performance by customer segment:",
            pd.read_csv(data / "ab_segment_summary.csv")
        )

    elif "experiment" in q or "free delivery" in q or "a/b" in q:
        return (
            "Free delivery increased order frequency "
            "but reduced contribution margin per user.",
            pd.read_csv(data / "ab_summary.csv")
        )

    elif "city" in q and (
        "profit" in q or "margin" in q or "loss" in q
    ):
        return (
            "City-wise night profitability:",
            pd.read_csv(data / "city_night_pnl.csv")
        )

    elif "city" in q and (
        "demand" in q or "orders" in q or "highest" in q
    ):
        df = pd.read_csv(data / "city_night_pnl.csv")

        return (
            "Bengaluru has the highest night demand "
            "with 10,070 delivered orders.",
            df
        )

    elif "profit" in q or "margin" in q or "economics" in q:
        return (
            "Night Owl has a negative contribution margin "
            "after fixed store costs.",
            pd.read_csv(data / "day_night_pnl.csv")
        )

    elif "repeat" in q or "retention" in q:
        return (
            "The Night Owl customer repeat rate is 85.72%.",
            None
        )

    elif "night" in q and "orders" in q:
        return (
            "Since launch, 29,343 night orders "
            "were delivered.",
            None
        )

    elif "aov" in q or "basket" in q:
        return (
            "Day AOV: ₹575.30. Night AOV: ₹475.08.",
            None
        )

    elif "on time" in q or "on-time" in q or "sla" in q:
        return (
            "Day on-time delivery: 66.58%. "
            "Night on-time delivery: 80.31%.",
            None
        )

    elif "refund" in q:
        return (
            "Day refund rate: 1.81%. "
            "Night refund rate: 2.72%. "
            "These rates are based on GMV.",
            None
        )

    elif "sql" in q or "business questions" in q:
        return (
            (base / "sql" / "query_results.txt").read_text(
                encoding="utf-8"
            ),
            None
        )

    elif "project" in q or "overview" in q:
        return (
            "Zippto Night Owl evaluates late-night delivery "
            "demand, profitability, operational performance "
            "and the impact of free delivery using Python, "
            "SQL, Power BI and statistical analysis.",
            None
        )

    else:
        return (
            "I could not match your question to a supported "
            "project topic. Try asking about demand, AOV, "
            "profitability, forecasting, refunds, data "
            "cleaning or the free-delivery experiment.",
            None
        )


for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("table") is not None:
            st.dataframe(
                message["table"],
                hide_index=True
            )


prompt = st.chat_input(
    "Ask anything about Zippto Night Owl..."
)

if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):

        try:
            answer, table = get_answer(prompt)

            st.markdown(answer)

            if table is not None:
                st.dataframe(table, hide_index=True)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "table": table
            })

        except Exception as e:
            st.error(str(e))

st.divider()
st.caption(
    "Rule-based business assistant | "
    "Read-only project results | Zippto Night Owl"
)