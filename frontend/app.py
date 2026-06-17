import html
import json
import os
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5000")


st.set_page_config(
    page_title="Security Header Scanner Dashboard",
    page_icon="shield",
    layout="wide",
)


def scan_url(target_url: str) -> dict:
    response = requests.post(
        f"{API_BASE_URL.rstrip('/')}/scan",
        json={"url": target_url},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def risk_color(risk_level: str) -> str:
    colors = {
        "EXCELLENT": "#16a34a",
        "LOW": "#22c55e",
        "MEDIUM": "#f59e0b",
        "HIGH": "#f97316",
        "CRITICAL": "#dc2626",
    }
    return colors.get(risk_level, "#64748b")


def build_gauge(score: int, risk_level: str) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "/100"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": risk_color(risk_level)},
                "steps": [
                    {"range": [0, 25], "color": "#fee2e2"},
                    {"range": [25, 50], "color": "#ffedd5"},
                    {"range": [50, 75], "color": "#fef3c7"},
                    {"range": [75, 90], "color": "#dcfce7"},
                    {"range": [90, 100], "color": "#bbf7d0"},
                ],
            },
        )
    )
    fig.update_layout(height=320, margin=dict(l=20, r=20, t=30, b=10))
    return fig


def build_pie(headers: dict) -> go.Figure:
    present = sum(1 for value in headers.values() if value)
    missing = len(headers) - present
    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Present", "Missing"],
                values=[present, missing],
                hole=0.55,
                marker={"colors": ["#22c55e", "#ef4444"]},
            )
        ]
    )
    fig.update_layout(height=320, margin=dict(l=20, r=20, t=30, b=10))
    return fig


def build_html_report(report: dict) -> str:
    rows = "\n".join(
        f"<tr><td>{html.escape(header)}</td><td>{'Present' if present else 'Missing'}</td></tr>"
        for header, present in report["headers"].items()
    )
    recommendations = "".join(
        f"<li>{html.escape(item)}</li>" for item in report.get("recommendations", [])
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Security Header Scanner Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 40px; color: #111827; }}
    h1 {{ margin-bottom: 8px; }}
    .summary {{ display: grid; grid-template-columns: repeat(2, minmax(220px, 1fr)); gap: 12px; margin: 24px 0; }}
    .metric {{ border: 1px solid #d1d5db; border-radius: 8px; padding: 14px; }}
    .label {{ color: #6b7280; font-size: 13px; }}
    .value {{ font-size: 20px; font-weight: 700; margin-top: 6px; }}
    table {{ border-collapse: collapse; width: 100%; margin-top: 18px; }}
    th, td {{ border: 1px solid #d1d5db; padding: 10px; text-align: left; }}
    th {{ background: #f3f4f6; }}
  </style>
</head>
<body>
  <h1>Security Header Scanner Report</h1>
  <p>Generated at {html.escape(report["scanTime"])}</p>
  <div class="summary">
    <div class="metric"><div class="label">Target</div><div class="value">{html.escape(report["target"])}</div></div>
    <div class="metric"><div class="label">Final URL</div><div class="value">{html.escape(report["finalUrl"])}</div></div>
    <div class="metric"><div class="label">Security Score</div><div class="value">{report["securityScore"]}/100</div></div>
    <div class="metric"><div class="label">Risk Level</div><div class="value">{html.escape(report["riskLevel"])}</div></div>
    <div class="metric"><div class="label">HTTPS Enabled</div><div class="value">{report["httpsEnabled"]}</div></div>
    <div class="metric"><div class="label">HTTP Status Code</div><div class="value">{report["statusCode"]}</div></div>
  </div>
  <h2>Header Analysis</h2>
  <table>
    <thead><tr><th>Header</th><th>Status</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
  <h2>Recommendations</h2>
  <ul>{recommendations}</ul>
</body>
</html>"""


st.title("Security Header Scanner Dashboard")
st.caption("Internal assessment dashboard for security header posture, HTTPS status, redirects, and report export.")

with st.sidebar:
    st.subheader("API Connection")
    st.write(f"Backend API: `{API_BASE_URL}`")
    st.write("Set `API_BASE_URL` when deploying Streamlit.")

with st.form("scan-form"):
    url = st.text_input("Website URL", placeholder="https://example.com")
    submitted = st.form_submit_button("Scan")

if submitted:
    if not url.strip():
        st.error("Enter a website URL to scan.")
    else:
        with st.spinner("Scanning headers..."):
            try:
                st.session_state["scan_report"] = scan_url(url.strip())
            except requests.HTTPError as exc:
                message = exc.response.text if exc.response is not None else str(exc)
                st.error(f"Scan failed: {message}")
            except requests.RequestException as exc:
                st.error(f"Unable to reach backend API: {exc}")

report = st.session_state.get("scan_report")

if report:
    score = int(report["securityScore"])
    risk = report["riskLevel"]

    metric_cols = st.columns(5)
    metric_cols[0].metric("Security Score", f"{score}/100")
    metric_cols[1].metric("Risk Level", risk)
    metric_cols[2].metric("HTTPS Status", "Enabled" if report["httpsEnabled"] else "Disabled")
    metric_cols[3].metric("Status Code", report["statusCode"])
    metric_cols[4].metric("Redirected", "Yes" if report.get("redirected") else "No")

    st.write(f"Final URL: `{report['finalUrl']}`")

    chart_cols = st.columns(2)
    with chart_cols[0]:
        st.plotly_chart(build_gauge(score, risk), use_container_width=True)
    with chart_cols[1]:
        st.plotly_chart(build_pie(report["headers"]), use_container_width=True)

    st.subheader("Header Analysis")
    header_rows = [
        {
            "Header": header,
            "Status": "✅ Present" if present else "❌ Missing",
        }
        for header, present in report["headers"].items()
    ]
    st.dataframe(pd.DataFrame(header_rows), hide_index=True, use_container_width=True)

    st.subheader("Recommendations")
    for recommendation in report.get("recommendations", []):
        st.write(f"- {recommendation}")

    st.subheader("Report Export")
    json_report = json.dumps(report, indent=2)
    html_report = build_html_report(report)
    filename_time = datetime.utcnow().strftime("%Y%m%d-%H%M%S")

    download_cols = st.columns(2)
    download_cols[0].download_button(
        "Download JSON report",
        data=json_report,
        file_name=f"security-scan-{filename_time}.json",
        mime="application/json",
    )
    download_cols[1].download_button(
        "Download HTML report",
        data=html_report,
        file_name=f"security-scan-{filename_time}.html",
        mime="text/html",
    )

    st.caption(f"Scan Timestamp: {report['scanTime']}")

