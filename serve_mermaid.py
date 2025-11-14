#!/usr/bin/env python3
"""
Minimal Flask server to render the CIM → INC lifecycle Mermaid diagram.

Usage:
    python3 serve_mermaid.py
Then open http://127.0.0.1:5050/ in a browser.
"""

from flask import Flask, render_template_string

app = Flask(__name__)

MERMAID_DIAGRAM = r"""
flowchart TD
    subgraph CIM_Case_Flow
        A[CIM Created\nstatus=new] -->|Analyst takes| B[Open\nsubstatus=in_progress]
        B -->|Send reply\n(waiting on reporter)| C[Open\nsubstatus=awaiting_reporter]
        C -->|Reporter replies| D[Open\nsubstatus=awaiting_analyst]
        D -->|Continue work| B
        B -->|Escalate to INC| E[Escalated to INC]
    end

    subgraph INC_Incident_Flow
        E -->|Create/Link| F[INC Created\nstatus=new]
        F --> G[Active/In Progress\n(owner = creator)]
        G -->|Quick Resolve| H[Resolved]
        H -->|Auto-close linked CIMs| I[CIM Resolved\ncorr marked completed]
        H -->|Reopen| G
    end

    subgraph Bulk_Interaction
        G -->|Bulk Reply| J[Bulk Correspondence\nwork_status=completed]
        J --> E
        C -->|Bulk Reply from Incident| J
    end

    style I fill:#d1fae5,color:#065f46,stroke:#059669
    style J fill:#ede9fe,color:#4338ca,stroke:#a855f7
"""

HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>CIM → INC Lifecycle (Mermaid)</title>
    <style>
      body { font-family: Inter, "Segoe UI", sans-serif; margin: 0; background: #f5f5f5; }
      .container { max-width: 960px; margin: 40px auto; background: white; padding: 32px; border-radius: 12px; box-shadow: 0 12px 24px rgba(15, 23, 42, 0.08); }
      h1 { margin-top: 0; color: #334155; }
      pre { background: #0f172a; color: #e2e8f0; padding: 16px; border-radius: 8px; overflow-x: auto; }
      .diagram { margin-top: 32px; }
    </style>
    <script type="module">
      import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs";
      mermaid.initialize({ startOnLoad: true, theme: "default" });
    </script>
  </head>
  <body>
    <div class="container">
      <h1>CIM → INC Lifecycle</h1>
      <p>This diagram visualises how a CIM case progresses through ownership and escalation into an INC incident (v1.7.7 logic).</p>
      <div class="diagram">
        <div class="mermaid">{{ mermaid_diagram | safe }}</div>
      </div>
    </div>
  </body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, mermaid_diagram=MERMAID_DIAGRAM.strip())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050)
