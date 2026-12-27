# AI Judgment Log – Zippto Night Owl

## 1. Role of Generative AI

ChatGPT was used as an analytical and technical support tool throughout the project. Its assistance included:

- Brainstorming analytical approaches and developing business logic.
- Suggesting Python, SQL and DAX code for data processing and analysis.
- Helping troubleshoot errors and refine calculations.
- Providing suggestions for dashboard design and visualization.
- Assisting with the drafting and presentation of the CFO recommendation memo.

## 2. Verification and Human Judgment

AI-generated suggestions were evaluated through practical execution and validation rather than accepted without review.

- Data cleaning was checked using before-and-after row counts, duplicate checks and timestamp validation.
- SQL results were cross-checked against Pandas outputs.
- Statistical significance and confidence intervals were calculated using Python and SciPy.
- Power BI calculations were tested using different city, date and daypart selections.
- Business recommendations were based on the resulting financial and experimental evidence.

## 3. An Actual AI Mistake and Its Correction

During the net GMV analysis, an initial AI-suggested approach attributed refunds using the refund transaction date instead of the original order date.

Further validation revealed that some refunds recorded after launch belonged to orders placed before launch. Including them would distort the launch-period financial analysis.

The logic was corrected by linking refund records to their original orders and applying the relevant date filter to the original order cohort.

This highlighted the importance of validating business definitions before accepting generated code.

## 4. Key Learning

Generative AI can accelerate analytical work, but its suggestions require verification, contextual understanding and independent judgment. The final conclusions must remain grounded in actual data and validated business logic.


## Streamlit Dashboard Development

- AI assisted with generating Python dashboard code, chart design, filter logic, debugging and deployment instructions.
- The Streamlit dashboard was developed as an alternative to public Power BI publishing because organizational account access was unavailable.
- Dashboard calculations were based on the existing analytical datasets.
- I executed the code locally, checked KPI values against Power BI, captured screenshots and deployed the dashboard using Render.
- AI assisted in resolving indentation errors and public dashboard theme issues.
- Night repeat rate is limited to the full launch period for individual cities or all cities.
- The deployed dashboard uses aggregated analytical data rather than individual customer records.
