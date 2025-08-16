from flask import Flask, request, render_template_string, jsonify
import pandas as pd

app = Flask(__name__)

# ---------- Load & prep data once at startup ----------
def load_latest_table(csv_path="financials.csv"):
    df = pd.read_csv(csv_path)
    numeric_cols = ["Total Revenue","Net Income","Total Assets","Total Liabilities","CFO"]
    df[numeric_cols] = df[numeric_cols].replace(",", "", regex=True).astype(float)
    df = df.sort_values(["Company","Fiscal Year"])

    # YoY helpers
    df["Revenue Growth (%)"]    = df.groupby("Company")["Total Revenue"].pct_change() * 100
    df["Net Income Growth (%)"] = df.groupby("Company")["Net Income"].pct_change() * 100

    # Latest-year snapshot per company
    latest = (
        df.groupby("Company")
          .apply(lambda g: g.sort_values("Fiscal Year").tail(1))
          .set_index("Company")
          [["Fiscal Year","Total Revenue","Net Income","CFO","Revenue Growth (%)","Net Income Growth (%)"]]
          .copy()
    )
    latest["Net Margin (%)"] = latest["Net Income"] / latest["Total Revenue"] * 100
    latest["CFO Margin (%)"] = latest["CFO"]        / latest["Total Revenue"] * 100
    return latest

LATEST = load_latest_table()

def fmt_money_m(x):   # amounts are in millions
    return f"${x:,.0f}M"

def fmt_pct(x):
    return f"{x:.1f}%"

def build_responses(latest):
    q1 = "Latest total revenue — " + "; ".join(
        f"{c}: {fmt_money_m(v)}" for c, v in latest["Total Revenue"].to_dict().items()
    )
    q2 = "Net income YoY — " + "; ".join(
        f"{c}: {fmt_pct(v)}" for c, v in latest["Net Income Growth (%)"].to_dict().items()
    )
    top_co = latest["Total Revenue"].idxmax()
    top_val = fmt_money_m(latest.loc[top_co, "Total Revenue"])
    top_year = int(latest.loc[top_co, "Fiscal Year"])
    q3 = f"Highest revenue in {top_year}: {top_co} with {top_val}."
    q4 = "CFO margin — " + "; ".join(
        f"{c}: {fmt_pct(v)}" for c, v in latest["CFO Margin (%)"].to_dict().items()
    )
    q5 = (
        "Quick summary: Microsoft shows the strongest momentum and margins; "
        "Apple is steady and highly profitable; Tesla is more volatile with lower margins."
    )
    return {
        "what is the total revenue?": q1,
        "how has net income changed over the last year?": q2,
        "which company had the highest revenue?": q3,
        "what is the cfo margin?": q4,
        "give me a quick summary.": q5,
    }

RESPONSES = build_responses(LATEST)

def answer(query: str) -> str:
    key = (query or "").strip().lower()
    return RESPONSES.get(
        key,
        "Sorry, I can only answer these: "
        + "; ".join(RESPONSES.keys())
    )

# ---------- Web UI ----------
PAGE = """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <title>Financial Chatbot (prototype)</title>
    <style>
      body { font-family: system-ui, sans-serif; max-width: 760px; margin: 40px auto; line-height: 1.4 }
      .q { margin: 6px 0; }
      input[type=text]{ width:100%; padding:10px; }
      button{ padding:10px 14px; margin-top:8px; cursor:pointer; }
      .ans{ margin-top:16px; padding:12px; background:#f5f5f7; border-radius:8px; }
      code{ background:#f0f0f0; padding:2px 6px; border-radius:4px; }
    </style>
  </head>
  <body>
    <h1>Financial Chatbot (prototype)</h1>
    <p>Type one of the predefined questions below:</p>
    <div class="q"><code>What is the total revenue?</code></div>
    <div class="q"><code>How has net income changed over the last year?</code></div>
    <div class="q"><code>Which company had the highest revenue?</code></div>
    <div class="q"><code>What is the CFO margin?</code></div>
    <div class="q"><code>Give me a quick summary.</code></div>

    <form method="post">
      <input type="text" name="q" placeholder="Ask a question…" autofocus />
      <button type="submit">Ask</button>
    </form>

    {% if answer %}
      <div class="ans"><strong>Answer:</strong> {{ answer }}</div>
    {% endif %}
  </body>
</html>
"""

@app.route("/", methods=["GET","POST"])
def home():
    ans = ""
    if request.method == "POST":
        ans = answer(request.form.get("q", ""))
    return render_template_string(PAGE, answer=ans)

# Optional JSON API: POST {"q": "..."}
@app.route("/api/ask", methods=["POST"])
def api_ask():
    data = request.get_json(force=True, silent=True) or {}
    return jsonify({"answer": answer(data.get("q", ""))})

if __name__ == "__main__":
    # run the dev server; visit http://127.0.0.1:5000/
    app.run(debug=True)
