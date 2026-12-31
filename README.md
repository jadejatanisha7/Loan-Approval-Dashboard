# Loan Approval Analysis Dashboard

An exploratory analysis of 52,000 loan applications, presented as Matplotlib charts and as a web dashboard.

![Dashboard overview](Images/dashboard.png)

## Key findings

| Area | Finding |
|---|---|
| Credit score | Approval is about 85% for scores of 700 and above and about 15% below 600 (the data has no scores from 600 to 699) |
| Age | Approval is about 73% for ages 25–44 and about 14–16% for under 25s and 55+ |
| Gender | Approval is about 64% for both male and female applicants |
| Correlation with approval | Credit score 0.62, loan amount requested 0.51, annual income 0.47 |

These findings describe this dataset only. They should not be read as real lending rules.

![Correlation heatmap](Images/heatmap.png)

![Approval rate by credit score](Images/approval-by-credit-score.png)

## Dataset

`Loan_Dataset.csv` has 52,000 rows and 27 columns covering applicant details, finances, credit score, loan details and approval status (1 = approved, 0 = rejected). It has no missing values or duplicate rows.

## What's included

- 13 Matplotlib visualizations: bar, line, scatter, pie, donut and heatmap
- A web dashboard with 4 KPIs, interactive charts and a correlation heatmap

## Tools

Python, Pandas, NumPy, Matplotlib, Flask, HTML, CSS, JavaScript, Chart.js

## Project structure

```
├── app.py
├── loan.py
├── Loan_Dataset.csv
├── README.md
├── Images/
├── templates/
│   └── dashboard.html
└── static/
    ├── css/style.css
    └── js/dashboard.js
```

## How to run

1. Install the libraries:

   ```bash
   pip install pandas numpy matplotlib flask
   ```

2. View the Matplotlib charts (close each window to see the next):

   ```bash
   python loan.py
   ```

3. Start the dashboard:

   ```bash
   python app.py
   ```

   Then open the address shown in the terminal, usually http://127.0.0.1:5000.

## Author

Tanisha Jadeja
