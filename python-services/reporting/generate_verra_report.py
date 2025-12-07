from weasyprint import HTML
import jinja2
import boto3
import json

TEMPLATE = """
<!doctype html>
<html>
<head><meta charset="utf-8"/><title>Verra Report</title></head>
<body>
  <h1>Project {{ project.name }}</h1>
  <p>Baseline period: {{ baseline.period_start }} - {{ baseline.period_end }}</p>
  <h2>Sequestration Summary</h2>
  <p>Total tCO2e: {{ totals.total_tco2e }}</p>
  <h3>Per-farm summary</h3>
  <ul>
  {% for f in farms %}
    <li>{{ f.name }} — {{ f.tco2e }} tCO2e (5th pct: {{ f.p5 }})</li>
  {% endfor %}
  </ul>
  <h2>Appendix</h2>
  <p>See attached GeoTIFFs and charts.</p>
</body>
</html>
"""

def render_report(project, baseline, farms, totals):
    tpl = jinja2.Template(TEMPLATE)
    html = tpl.render(project=project, baseline=baseline, farms=farms, totals=totals)
    pdf = HTML(string=html).write_pdf()
    # store PDF to S3
    s3 = boto3.client('s3')
    key = f"reports/{project['id']}/verra_report.pdf"
    s3.put_object(Bucket='mrv-evidence', Key=key, Body=pdf, ContentType='application/pdf')
    return key
