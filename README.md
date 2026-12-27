# Zippto Night Owl – Business & Data Analytics

**Author:** Pranjal Prajapati  
**Project:** India AI Open – Data Analyst Assessment, Round 2

## Project Overview

This project evaluates the business performance, operational efficiency and financial viability of Zippto's Night Owl delivery service across Bengaluru, Mumbai, Gurugram and Hyderabad.

The objective is to determine whether the service should be expanded, optimized or discontinued based on data-driven evidence.

## Business Objectives

- Analyze daytime and nighttime order performance.
- Evaluate customer demand and retention.
- Measure delivery efficiency and refund performance.
- Calculate contribution margins and break-even requirements.
- Evaluate the effectiveness of the Free Delivery A/B experiment.
- Develop actionable business recommendations.

## Tools and Technologies

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- SciPy
- Statsmodels
- SQL and SQLite
- Microsoft Power BI
- Visual Studio Code

## Key Findings

| Business Metric | Result |
|---|---:|
| Raw transaction records | 340,249 |
| Cleaned transaction records | 335,647 |
| Delivered orders since launch | 173,726 |
| Night Owl delivered orders | 29,343 |
| Night Owl order share | 16.89% |
| Daytime AOV | ₹575.30 |
| Nighttime AOV | ₹475.08 |
| Nighttime on-time delivery | 80.31% |
| Nighttime repeat customer rate | 85.72% |
| Average weekday night orders | 511.41 |
| Average weekend night orders | 523.44 |
| Daytime contribution margin per order | ₹94.88 |
| Nighttime contribution margin per order | −₹25.62 |
| Night Owl contribution loss | ₹751,693.05 |
| Estimated night break-even orders | 45,732 |

## City-wise Night Owl Profitability

| City | Contribution Margin per Order |
|---|---:|
| Bengaluru | −₹5.61 |
| Mumbai | −₹13.36 |
| Gurugram | −₹55.24 |
| Hyderabad | −₹56.49 |

Bengaluru is closest to achieving break-even, followed by Mumbai.

## A/B Experiment Results

| Metric | Relative Lift | Statistical Significance |
|---|---:|---|
| Conversion rate | +1.67% | Not significant |
| Orders per user | +14.85% | Significant |
| Customer-weighted AOV | −0.09% | Not significant |
| Variable contribution margin per user | −33.13% | Significant |

The experiment included 42,000 assigned users. The Sample Ratio Mismatch (SRM) test returned a p-value of 0.3389, indicating no statistically significant evidence of an allocation mismatch.

The Free Delivery experiment increased order frequency but significantly reduced variable contribution margin per assigned user. Its initial positive frequency effect also weakened over time.

## Business Recommendation

**Hold and Optimize**

Night Owl demonstrates meaningful customer demand and strong delivery performance. However, its current operating model remains unprofitable.

The recommended approach is to prioritize cost optimization, targeted promotions and controlled city-level improvements before expanding the service.

## Power BI Dashboard

The interactive dashboard contains five pages with city, date, daypart and experiment group filters across relevant pages.

It includes demand trends, delivery performance, customer repeat rate, contribution margins, break-even analysis and A/B experiment results.

### Executive Overview

![Executive Overview](dashboard/screenshots/01_executive_overview.png)

### Demand and Operations

![Demand and Operations](dashboard/screenshots/02_demand_operations.png)

### Unit Economics

![Unit Economics](dashboard/screenshots/03_unit_economics.png)

### A/B Experiment

![A/B Experiment](dashboard/screenshots/04_ab_experiment.png)

### A/B Segment Details

![A/B Segment Details](dashboard/screenshots/05_ab_segment_details.png)

## Project Structure

```text
zippto-night-owl/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 01_inspection_cleaning.py
│   ├── 02_eda_visualizations.py
│   ├──03_unit_economics_ab_test.py
|   └── 04_bonus_forecasting.py
├── sql/
│   ├── database_setup.py
│   ├── 12_business_questions.sql
│   ├── run_queries.py
│   └── query_results.txt
├── dashboard/
│   ├── zippto_night_owl.pbix
│   └── screenshots/
├── docs/
│   ├── cfo_recommendation_memo.pdf
│   ├── ai_judgment_log.md
│   ├── data_dictionary.md
│   └── data_cleaning_log.md
├── requirements.txt
├── .gitignore
└── README.md
```

## How to Run the Project

Place the original assessment dataset inside `data/raw/` and ensure that the `data/processed/` and `dashboard/screenshots/` directories exist.

Run the following commands from the project root directory.

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Data Cleaning

```bash
python notebooks/01_inspection_cleaning.py
```

### Exploratory Data Analysis

```bash
python notebooks/02_eda_visualizations.py
```

### SQL Analysis

```bash
python sql/database_setup.py
python sql/run_queries.py
```

### Unit Economics and A/B Testing

```bash
python notebooks/03_unit_economics_ab_test.py
```

### Power BI Dashboard

Open the Power BI file using Power BI Desktop, update the data source paths if required and refresh the dataset.

## Data and Code Validation

The following validation checks were completed:

- Python dependency and library import checks.
- Removal of 1,133 exact duplicate records.
- Removal of 2,569 additional duplicate order IDs.
- Removal of 900 test records after deduplication.
- Zero remaining duplicate order IDs.
- Zero invalid timestamps.
- Zero unmatched customers in the cleaned dataset.
- Successful matching of all 10,005 refund records to original orders.
- Successful execution of all 12 SQL business questions.
- Cross-verification of SQL and Pandas results.
- Successful execution of financial analysis and A/B testing scripts.
- Dashboard KPI and filter responsiveness checks.

## Analytical Assumptions and Limitations

- Night Owl is defined as 00:00 to before 04:00 IST.
- Launch-period analysis begins on 28 September 2026.
- Refunds are attributed to their original orders.
- Refund-adjusted revenue assumes a 22% margin impact on refunded GMV.
- Fixed night store costs include all eligible calendar nights.
- Break-even estimates assume constant variable contribution margin per order.
- Product category analysis is unavailable because the dataset does not contain product category information.
- A/B segment comparisons are descriptive and do not establish subgroup statistical significance.
- Average daily night demand includes all 57 calendar days since launch, including zero-order dates.
- SQL contribution margin calculations are presented before refund adjustment, while the final financial analysis includes refund adjustments.
- Night customer repeat rate measures customers with at least two delivered night orders within the selected period.
- Raw assessment data is excluded from the planned public repository. Access to the original dataset is required to reproduce the analysis.

## Bonus: 4-Week Demand Forecasting

A SARIMAX model was used to forecast daily Night Owl
demand, with a 7-day holdout validation.

- Training period: 49 days
- Testing period: 7 days
- MAPE: 4.04%
- RMSE: 29.02 orders
- Weekly baseline RMSE: 31.43 orders
- Forecast period: 23 Nov - 20 Dec 2026
- Total predicted orders: 14,164
- Average daily predicted orders: 505.86

The forecast suggests relatively stable daily demand.

Note: 23 November was excluded from model training
because of an unexplained zero-order observation.
Validation is limited to one week.

## Bonus C – Ask the Data Chatbot

An interactive Streamlit-based business assistant
for exploring Zippto Night Owl project results.

### Features

- Natural-language question input
- Interactive chat interface and chat history
- Read-only SQLite database connection
- All 12 business questions with SQL execution
- Financial and operational insights
- A/B experiment analysis
- Demand forecasting results
- CFO recommendation and project methodology

### Run the Chatbot

python -m streamlit run app.py

### Limitations

The chatbot uses rule-based question matching,
predefined SQL queries and existing project results.
It does not require an external AI API.
Unsupported questions receive a fallback response.

### Forecasting Visualizations

![Model Validation](dashboard/screenshots/forecast_validation.png)

![28-Day Forecast](dashboard/screenshots/forecast_28_days.png)

## Documentation

- [CFO Recommendation Memo](docs/cfo_recommendation_memo.pdf)
- [Data Dictionary](docs/data_dictionary.md)
- [Data Cleaning Log](docs/data_cleaning_log.md)
- [AI Judgment Log](docs/ai_judgment_log.md)
- [SQL Business Questions](sql/12_business_questions.sql)
- [SQL Query Results](sql/query_results.txt)
- [Overall Project Report](docs/Zippto_Overall_Project_Report.pdf)
- [12 Business Questions – SQL Report](docs/Zippto_12_Business_Questions.pdf)

## Conclusion

The project combines data cleaning, exploratory analysis, SQL, financial modeling, experimentation and business intelligence to support an evidence-based decision on the future of Zippto's Night Owl service.

The findings support a Hold and Optimize strategy focused on improving unit economics, reducing operational costs and implementing targeted city-level interventions before expanding the Night Owl service.

## Live Interactive Dashboard

[Open Live Streamlit Dashboard](https://zippto-night-owl-dashboard-ngul.onrender.com)

The project includes a five-page interactive Streamlit dashboard deployed on Render.

### Dashboard Pages

1. Executive Overview
2. Demand & Operations
3. Unit Economics
4. A/B Experiment
5. A/B Segment Details

The dashboard supports date, city, daypart and experiment group filters on the relevant pages. It uses aggregated analytical datasets.

Night repeat rate is calculated for the full launch period and supports individual cities or all cities.

### Run Dashboard Locally

```bash
pip install -r requirements.txt
python -m streamlit run dashboard_app.py
```

### Live Dashboard Screenshots

![Executive Overview](dashboard/screenshots/07_streamlit_executive_overview.png)

![Demand and Operations](dashboard/screenshots/08_streamlit_demand_operations.png)

![Unit Economics](dashboard/screenshots/09_streamlit_unit_economics.png)

![AB Experiment](dashboard/screenshots/10_streamlit_ab_experiment.png)

![AB Segment Details](dashboard/screenshots/11_streamlit_ab_segment_details.png)

The original Power BI dashboard is also retained in the repository.

Note: The free Render service may take some time to load after inactivity.
