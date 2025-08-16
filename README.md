# Financial Chatbot 

**Short version:** I pulled basic financials (revenue, net income, assets, liabilities, CFO) for Apple, Microsoft, and Tesla from their 10-Ks (FY22–FY24), ran a quick pandas analysis (YoY % and simple margins), and wrapped a tiny Flask app around it so it can answer a few predefined questions.

## How it works 
- I saved the numbers into `financials.csv` (amounts in **millions**).
- On startup, the app loads the CSV with pandas, sorts by company/year, computes:
  - YoY % for revenue and net income
  - latest-year snapshot per company
  - simple ratios: **Net Margin (%)** and **CFO Margin (%)**
- The “chatbot” doesn’t do NLP. It just matches a small set of exact questions to answers built from that latest-year table.

## What I can ask 
Type these exactly (case-insensitive):
- `What is the total revenue?`
- `How has net income changed over the last year?`
- `Which company had the highest revenue?`
- `What is the CFO margin?`
- `Give me a quick summary.`

## How to run it
1) In the folder with `app.py` and `financials.csv`:
   ```bash
   pip install flask pandas
   python app.py
