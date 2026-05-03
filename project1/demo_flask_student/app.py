from a2wsgi import ASGIMiddleware

import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly

from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired

from flask_bootstrap import Bootstrap
from flask_moment import Moment

from flask import Flask, request, render_template, session, redirect, url_for
from markupsafe import Markup

app = Flask(__name__)
app.config['SECRET_KEY'] = 'Jwmov456lmp'

bootstrap = Bootstrap(app)
moment = Moment(app)


class NameForm(FlaskForm):
    name = StringField('Enter the Drug Name to Analyze', validators=[DataRequired()])
    submit = SubmitField('Submit')


@app.route('/', methods=['GET', 'POST'])
def index():
    return render_template('index.html')


@app.route('/db/', methods=['GET', 'POST'])
def dbQuery():
    from sqlalchemy import text

    queries = [
        {
            'title': '1. Master KPI Summary',
            'desc':  'All seven KPI values populated by the refresh_all_kpis() stored procedure.',
            'sql':   """SELECT kpi_id, kpi_name, kpi_value, benchmark_low,
       benchmark_high, direction, threshold_status, last_updated
FROM   dashboard_kpi_summary
ORDER BY kpi_id;""",
        },
        {
            'title': '2. KPI 1 - Female 7-Day Readmission Rate',
            'desc':  'Female adults discharged alive who are readmitted within 7 days.',
            'sql':   """SELECT
    (SELECT COUNT(DISTINCT a1.subject_id)
     FROM   hu_mimiciii_db.admissions a1
     JOIN   hu_mimiciii_db.admissions a2
            ON  a1.subject_id = a2.subject_id
            AND a2.admittime  > a1.dischtime
            AND a2.admittime <= a1.dischtime + INTERVAL 7 DAY
     JOIN   hu_mimiciii_db.patients p
            ON  a1.subject_id = p.subject_id
     WHERE  p.gender = 'F'
       AND  TIMESTAMPDIFF(YEAR, p.dob, a1.admittime) >= 18
       AND  a1.hospital_expire_flag = 0) AS numerator,
    (SELECT COUNT(DISTINCT a.subject_id)
     FROM   hu_mimiciii_db.admissions a
     JOIN   hu_mimiciii_db.patients   p ON a.subject_id = p.subject_id
     WHERE  p.gender = 'F'
       AND  TIMESTAMPDIFF(YEAR, p.dob, a.admittime) >= 18
       AND  a.hospital_expire_flag = 0) AS denominator;""",
        },
        {
            'title': '3. KPI 2 - ICU 48-Hour Readmission Rate',
            'desc':  'ICU patients discharged alive who return to the ICU within 48 hours.',
            'sql':   """SELECT
    (SELECT COUNT(DISTINCT i1.subject_id)
     FROM   hu_mimiciii_db.icustays   i1
     JOIN   hu_mimiciii_db.icustays   i2
            ON  i1.subject_id = i2.subject_id
            AND i2.intime     > i1.outtime
            AND i2.intime    <= i1.outtime + INTERVAL 48 HOUR
     JOIN   hu_mimiciii_db.admissions a
            ON  a.hadm_id = i1.hadm_id
     WHERE  a.hospital_expire_flag = 0) AS numerator,
    (SELECT COUNT(DISTINCT i.subject_id)
     FROM   hu_mimiciii_db.icustays   i
     JOIN   hu_mimiciii_db.admissions a ON a.hadm_id = i.hadm_id
     WHERE  a.hospital_expire_flag = 0) AS denominator;""",
        },
        {
            'title': '4. KPI 3 - Neonatal Mortality Rate (overall)',
            'desc':  'Newborn admissions where the baby did not survive to discharge.',
            'sql':   """SELECT SUM(hospital_expire_flag) AS deaths,
       COUNT(*)                  AS admissions,
       ROUND(SUM(hospital_expire_flag) * 100.0 / COUNT(*), 4) AS mortality_pct
FROM   hu_mimiciii_db.admissions
WHERE  admission_type = 'NEWBORN';""",
        },
        {
            'title': '5. KPI 3 (drilldown) - Neonatal Mortality by Ethnicity',
            'desc':  'Same as KPI 3 but stratified by recorded ethnicity.',
            'sql':   """SELECT ethnicity,
       COUNT(*)                                                AS admissions,
       SUM(hospital_expire_flag)                               AS deaths,
       ROUND(SUM(hospital_expire_flag) * 100.0 / COUNT(*), 4)  AS mortality_pct
FROM   hu_mimiciii_db.admissions
WHERE  admission_type = 'NEWBORN'
GROUP BY ethnicity
ORDER BY mortality_pct DESC;""",
        },
        {
            'title': '6. KPI 4 - Mortality, Age >=60 with Comorbidities',
            'desc':  'Mortality among elderly patients carrying two or more distinct ICD-9 diagnoses.',
            'sql':   """SELECT SUM(CASE WHEN a.hospital_expire_flag = 1 THEN 1 ELSE 0 END) AS deaths,
       COUNT(*)                                                    AS admissions,
       ROUND(SUM(CASE WHEN a.hospital_expire_flag = 1 THEN 1 ELSE 0 END)
             * 100.0 / COUNT(*), 4) AS mortality_pct
FROM   hu_mimiciii_db.admissions a
JOIN   hu_mimiciii_db.patients   p ON a.subject_id = p.subject_id
JOIN   (SELECT hadm_id
        FROM   hu_mimiciii_db.diagnoses_icd
        GROUP BY hadm_id
        HAVING COUNT(DISTINCT icd9_code) >= 2) d ON d.hadm_id = a.hadm_id
WHERE  TIMESTAMPDIFF(YEAR, p.dob, a.admittime) >= 60;""",
        },
        {
            'title': '7. KPI 5 - Claims Denial Rate (CONCEPTUAL)',
            'desc':  'Synthetic SynPUF-style claims table. Denial rate = denied / total claims.',
            'sql':   """SELECT SUM(is_denied)                                          AS denied,
       COUNT(*)                                                AS total_claims,
       ROUND(SUM(is_denied) * 100.0 / COUNT(*), 4)             AS denial_pct
FROM   claims;""",
        },
        {
            'title': '8. KPI 6 - Claims Leakage Rate (CONCEPTUAL)',
            'desc':  'Synthetic SynPUF-style claims table. Leakage = (billed - paid) / billed.',
            'sql':   """SELECT ROUND(SUM(billed_amount), 2)                            AS billed,
       ROUND(SUM(paid_amount),   2)                            AS paid,
       ROUND(SUM(billed_amount - paid_amount), 2)              AS lost,
       ROUND(SUM(billed_amount - paid_amount) * 100.0
             / NULLIF(SUM(billed_amount), 0), 4)               AS leakage_pct
FROM   claims;""",
        },
        {
            'title': '9. KPI 7 - Knee/Hip Replacement Volume',
            'desc':  'Distinct admissions with an ICD-9 procedure code for knee or hip replacement (8151-8155).',
            'sql':   """SELECT icd9_code,
       COUNT(DISTINCT hadm_id) AS procedures
FROM   hu_mimiciii_db.procedures_icd
WHERE  icd9_code IN ('8151','8152','8153','8154','8155')
GROUP BY icd9_code
ORDER BY procedures DESC;""",
        },
        {
            'title': '10. Yearly Female 7-Day Readmissions',
            'desc':  'Counts roll up by year for the dashboard time-series chart.',
            'sql':   """SELECT YEAR(a1.admittime) AS year,
       COUNT(DISTINCT a1.subject_id) AS readmissions
FROM   hu_mimiciii_db.admissions a1
JOIN   hu_mimiciii_db.admissions a2
       ON  a1.subject_id = a2.subject_id
       AND a2.admittime  > a1.dischtime
       AND a2.admittime <= a1.dischtime + INTERVAL 7 DAY
JOIN   hu_mimiciii_db.patients p ON a1.subject_id = p.subject_id
WHERE  p.gender = 'F'
  AND  TIMESTAMPDIFF(YEAR, p.dob, a1.admittime) >= 18
  AND  a1.hospital_expire_flag = 0
GROUP BY YEAR(a1.admittime)
ORDER BY year;""",
        },
        {
            'title': '11. Local Project Indexes',
            'desc':  'Proves indexes were created on the local KPI tables for fast lookups.',
            'sql':   """SELECT table_name, index_name, column_name, seq_in_index
FROM   information_schema.statistics
WHERE  table_schema = 'student_pratham_sowjanya_hiren_project_db'
ORDER BY table_name, index_name, seq_in_index;""",
        },
    ]

    for q in queries:
        try:
            rows = [dict(r) for r in db.session.execute(text(q['sql'])).mappings()]
            df = pd.DataFrame(rows)
            for col in df.columns:
                if df[col].dtype == 'object':
                    sample = df[col].dropna().head(1)
                    if len(sample) > 0 and hasattr(sample.iloc[0], 'as_tuple'):
                        df[col] = df[col].astype(float)
            q['html'] = Markup(df.to_html(
                classes='table table-striped table-bordered table-sm',
                index=False
            )) if not df.empty else Markup('<p><em>No rows returned.</em></p>')
            q['error'] = None
        except Exception as exc:
            q['html'] = None
            q['error'] = str(exc)

    return render_template('dbquery.html', queries=queries)


@app.route('/chart/', methods=['GET', 'POST'])
def myChart():
    from sqlalchemy import text

    sql1 = """
        SELECT ethnicity,
               COUNT(*) AS admissions,
               SUM(hospital_expire_flag) AS deaths,
               ROUND(SUM(hospital_expire_flag) * 100.0 / COUNT(*), 2) AS mortality_pct
        FROM   hu_mimiciii_db.admissions
        WHERE  admission_type = 'NEWBORN'
        GROUP BY ethnicity
        HAVING admissions >= 1
        ORDER BY mortality_pct DESC
    """
    df1 = pd.DataFrame([dict(r) for r in db.session.execute(text(sql1)).mappings()])
    if not df1.empty:
        df1['mortality_pct'] = df1['mortality_pct'].astype(float)
        df1['admissions']    = df1['admissions'].astype(int)
        df1['deaths']        = df1['deaths'].astype(int)
    fig1 = px.bar(
        df1, x='ethnicity', y='mortality_pct',
        text='mortality_pct', color='ethnicity',
        title='Neonatal Mortality Rate by Ethnicity (%)',
        labels={'ethnicity': 'Ethnicity', 'mortality_pct': 'Mortality (%)'},
        height=500,
    )
    fig1.update_traces(texttemplate='%{text}%', textposition='outside')
    fig1.update_layout(xaxis_tickangle=-30)
    graphJSON1 = json.dumps(fig1, cls=plotly.utils.PlotlyJSONEncoder)

    sql2 = """
        SELECT p.subject_id,
               LEAST(TIMESTAMPDIFF(YEAR, p.dob, MIN(a.admittime)), 91) AS age
        FROM   hu_mimiciii_db.patients   p
        JOIN   hu_mimiciii_db.admissions a ON a.subject_id = p.subject_id
        GROUP BY p.subject_id, p.dob
    """
    df2 = pd.DataFrame([dict(r) for r in db.session.execute(text(sql2)).mappings()])
    df2 = df2.dropna(subset=['age'])
    df2['age'] = df2['age'].astype(float)
    fig2 = px.histogram(
        df2, x='age', nbins=20,
        title='Patient Age Distribution (capped at 91 per MIMIC de-id)',
        labels={'age': 'Age (years)', 'count': 'Number of Patients'},
        height=450,
    )
    graphJSON2 = json.dumps(fig2, cls=plotly.utils.PlotlyJSONEncoder)

    sql3 = """
        SELECT icd9_code,
               COUNT(DISTINCT hadm_id) AS procedures
        FROM   hu_mimiciii_db.procedures_icd
        WHERE  icd9_code IN ('8151','8152','8153','8154','8155')
        GROUP BY icd9_code
        ORDER BY procedures DESC
    """
    df3 = pd.DataFrame([dict(r) for r in db.session.execute(text(sql3)).mappings()])
    icd_labels = {
        '8151': '8151 Total hip',
        '8152': '8152 Partial hip',
        '8153': '8153 Hip revision',
        '8154': '8154 Total knee',
        '8155': '8155 Knee revision',
    }
    if not df3.empty:
        df3['procedures'] = df3['procedures'].astype(int)
        df3['icd9_code']  = df3['icd9_code'].map(icd_labels).fillna(df3['icd9_code'])
    fig3 = px.bar(
        df3, x='icd9_code', y='procedures',
        text='procedures', color='icd9_code',
        title='Knee / Hip Replacement Volume by ICD-9 Procedure',
        labels={'icd9_code': 'ICD-9 Procedure Code', 'procedures': 'Number of Admissions'},
        height=450,
    )
    fig3.update_traces(textposition='outside')
    graphJSON3 = json.dumps(fig3, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template(
        'mychart.html',
        graphJSON1=graphJSON1,
        graphJSON2=graphJSON2,
        graphJSON3=graphJSON3,
    )


@app.route('/dashboard/', methods=['GET', 'POST'])
def demoDash():
    from sqlalchemy import text

    kpi_sql = """
        SELECT kpi_id, kpi_name, kpi_value, benchmark_low,
               benchmark_high, direction, threshold_status
        FROM   dashboard_kpi_summary
        ORDER BY kpi_id
    """
    kpi_rows = [dict(r) for r in db.session.execute(text(kpi_sql)).mappings()]

    sql_female_yearly = """
        SELECT YEAR(a1.admittime) AS year,
               COUNT(DISTINCT a1.subject_id) AS readmissions
        FROM   hu_mimiciii_db.admissions a1
        JOIN   hu_mimiciii_db.admissions a2
               ON  a1.subject_id = a2.subject_id
               AND a2.admittime  > a1.dischtime
               AND a2.admittime <= a1.dischtime + INTERVAL 7 DAY
        JOIN   hu_mimiciii_db.patients p
               ON  a1.subject_id = p.subject_id
        WHERE  p.gender = 'F'
          AND  TIMESTAMPDIFF(YEAR, p.dob, a1.admittime) >= 18
          AND  a1.hospital_expire_flag = 0
        GROUP BY YEAR(a1.admittime)
    """
    sql_icu_yearly = """
        SELECT YEAR(i1.intime) AS year,
               COUNT(DISTINCT i1.subject_id) AS readmissions
        FROM   hu_mimiciii_db.icustays   i1
        JOIN   hu_mimiciii_db.icustays   i2
               ON  i1.subject_id = i2.subject_id
               AND i2.intime     > i1.outtime
               AND i2.intime    <= i1.outtime + INTERVAL 48 HOUR
        JOIN   hu_mimiciii_db.admissions a
               ON  a.hadm_id = i1.hadm_id
        WHERE  a.hospital_expire_flag = 0
        GROUP BY YEAR(i1.intime)
    """
    df_f = pd.DataFrame([dict(r) for r in db.session.execute(text(sql_female_yearly)).mappings()])
    df_i = pd.DataFrame([dict(r) for r in db.session.execute(text(sql_icu_yearly)).mappings()])

    df_f['kpi'] = 'Female 7-day Readmission'
    df_i['kpi'] = 'ICU 48-hour Readmission'
    df_combined = pd.concat([df_f, df_i], ignore_index=True)
    if not df_combined.empty:
        df_combined['readmissions'] = df_combined['readmissions'].astype(int)
        df_combined = df_combined.sort_values('year')
        unique_years = sorted(df_combined['year'].unique())
        year_to_label = {y: f'Year {i+1}' for i, y in enumerate(unique_years)}
        df_combined['period'] = df_combined['year'].map(year_to_label)

    fig_a = px.bar(
        df_combined, x='period', y='readmissions', color='kpi',
        barmode='group',
        text='readmissions',
        title='Readmissions by Year (sequential): Female 7-day vs ICU 48-hour',
        labels={'period': 'Year (sequential, MIMIC dates de-identified)',
                'readmissions': 'Readmitted Patients', 'kpi': 'KPI'},
        height=500,
    )
    fig_a.update_traces(textposition='outside', textfont_size=13)
    fig_a.update_layout(
        font=dict(size=14),
        title_font_size=18,
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        margin=dict(l=60, r=40, t=80, b=60),
    )
    graphJSON_a = json.dumps(fig_a, cls=plotly.utils.PlotlyJSONEncoder)

    sql_b = """
        SELECT ethnicity,
               COUNT(*) AS admissions,
               SUM(hospital_expire_flag) AS deaths,
               ROUND(SUM(hospital_expire_flag) * 100.0 / COUNT(*), 2) AS mortality_pct
        FROM   hu_mimiciii_db.admissions
        WHERE  admission_type = 'NEWBORN'
        GROUP BY ethnicity
        ORDER BY mortality_pct DESC
    """
    df_b = pd.DataFrame([dict(r) for r in db.session.execute(text(sql_b)).mappings()])
    if not df_b.empty:
        df_b['mortality_pct'] = df_b['mortality_pct'].astype(float)
        df_b = df_b.sort_values('mortality_pct', ascending=True)
    fig_b = px.bar(
        df_b, y='ethnicity', x='mortality_pct',
        orientation='h',
        text='mortality_pct', color='ethnicity',
        title='Neonatal Mortality by Ethnicity (%)',
        labels={'ethnicity': '', 'mortality_pct': 'Mortality (%)'},
        height=600,
    )
    fig_b.update_traces(texttemplate='%{text}%', textposition='outside', textfont_size=13)
    fig_b.update_layout(
        font=dict(size=13),
        title_font_size=18,
        showlegend=False,
        margin=dict(l=260, r=80, t=80, b=60),
        yaxis=dict(automargin=True),
    )
    graphJSON_b = json.dumps(fig_b, cls=plotly.utils.PlotlyJSONEncoder)

    sql_c = """
        SELECT icd9_code,
               COUNT(DISTINCT hadm_id) AS procedures
        FROM   hu_mimiciii_db.procedures_icd
        WHERE  icd9_code IN ('8151','8152','8153','8154','8155')
        GROUP BY icd9_code
        ORDER BY procedures DESC
    """
    df_c = pd.DataFrame([dict(r) for r in db.session.execute(text(sql_c)).mappings()])
    icd_labels = {
        '8151': '8151 Total hip',
        '8152': '8152 Partial hip',
        '8153': '8153 Hip revision',
        '8154': '8154 Total knee',
        '8155': '8155 Knee revision',
    }
    if not df_c.empty:
        df_c['procedures'] = df_c['procedures'].astype(int)
        df_c['icd9_code']  = df_c['icd9_code'].map(icd_labels).fillna(df_c['icd9_code'])
    fig_c = px.bar(
        df_c, x='icd9_code', y='procedures',
        text='procedures', color='icd9_code',
        title='Knee / Hip Replacement Volume',
        labels={'icd9_code': 'ICD-9 Procedure Code', 'procedures': 'Number of Admissions'},
        height=500,
    )
    fig_c.update_traces(textposition='outside', textfont_size=14)
    fig_c.update_layout(
        font=dict(size=14),
        title_font_size=18,
        showlegend=False,
        margin=dict(l=60, r=40, t=80, b=80),
    )
    graphJSON_c = json.dumps(fig_c, cls=plotly.utils.PlotlyJSONEncoder)

    importance_map = {
        1: 75,
        2: 80,
        3: 95,
        4: 90,
        5: 85,
        6: 88,
        7: 55,
    }
    performance_map = {'GREEN': 82, 'YELLOW': 50, 'RED': 18}
    color_map       = {'GREEN': '#2ecc71', 'YELLOW': '#f39c12', 'RED': '#e74c3c'}

    q_x      = []
    q_y      = []
    q_text   = []
    q_color  = []
    q_hover  = []
    q_legend = []
    for k in kpi_rows:
        kpi_id  = k['kpi_id']
        status  = k['threshold_status']
        q_x.append(performance_map.get(status, 50))
        q_y.append(importance_map.get(kpi_id, 60))
        q_text.append(f"KPI {kpi_id}")
        q_color.append(color_map.get(status, '#999'))
        q_hover.append(f"<b>{k['kpi_name']}</b><br>Status: {status}<br>Value: {float(k['kpi_value']):.2f}")
        q_legend.append(f"KPI {kpi_id}: {k['kpi_name']}")

    fig_q = go.Figure()

    fig_q.add_shape(type='rect', x0=0,  y0=50, x1=50, y1=100,
                    fillcolor='rgba(231, 76, 60, 0.10)', line=dict(width=0), layer='below')
    fig_q.add_shape(type='rect', x0=50, y0=50, x1=100, y1=100,
                    fillcolor='rgba(46, 204, 113, 0.10)', line=dict(width=0), layer='below')
    fig_q.add_shape(type='rect', x0=0,  y0=0,  x1=50, y1=50,
                    fillcolor='rgba(243, 156, 18, 0.10)', line=dict(width=0), layer='below')
    fig_q.add_shape(type='rect', x0=50, y0=0,  x1=100, y1=50,
                    fillcolor='rgba(149, 165, 166, 0.08)', line=dict(width=0), layer='below')

    fig_q.add_shape(type='line', x0=50, y0=0,  x1=50, y1=100,
                    line=dict(color='#888', width=1, dash='dash'))
    fig_q.add_shape(type='line', x0=0,  y0=50, x1=100, y1=50,
                    line=dict(color='#888', width=1, dash='dash'))

    fig_q.add_annotation(x=25, y=97,
                         text='<b>INVEST IMMEDIATELY</b><br>High importance, weak performance',
                         showarrow=False, font=dict(size=12, color='#c0392b'))
    fig_q.add_annotation(x=75, y=97,
                         text='<b>MAINTAIN</b><br>High importance, strong performance',
                         showarrow=False, font=dict(size=12, color='#27ae60'))
    fig_q.add_annotation(x=25, y=3,
                         text='<b>MONITOR</b><br>Lower urgency, weak performance',
                         showarrow=False, font=dict(size=12, color='#d35400'))
    fig_q.add_annotation(x=75, y=3,
                         text='<b>HOLD STEADY</b><br>Lower urgency, strong performance',
                         showarrow=False, font=dict(size=12, color='#7f8c8d'))

    fig_q.add_trace(go.Scatter(
        x=q_x,
        y=q_y,
        mode='markers+text',
        marker=dict(size=28, color=q_color, line=dict(width=2, color='black')),
        text=q_text,
        textposition='top center',
        textfont=dict(size=14, color='#000'),
        hovertext=q_hover,
        hoverinfo='text',
        showlegend=False,
    ))

    legend_lines = '<br>'.join(q_legend)
    fig_q.add_annotation(
        xref='paper', yref='paper',
        x=1.02, y=1.0,
        xanchor='left', yanchor='top',
        text=f"<b>KPI legend</b><br>{legend_lines}",
        showarrow=False,
        align='left',
        font=dict(size=11, color='#222'),
        bgcolor='rgba(255,255,255,0.9)',
        bordercolor='#ccc',
        borderwidth=1,
        borderpad=8,
    )

    fig_q.update_layout(
        title='Quadrant Analysis: Performance vs Strategic Importance',
        title_font_size=18,
        font=dict(size=13),
        xaxis=dict(title='Performance vs benchmark',
                   range=[0, 100],
                   tickvals=[18, 50, 82],
                   ticktext=['RED (weak)', 'YELLOW', 'GREEN (strong)']),
        yaxis=dict(title='Strategic importance to the CMO',
                   range=[0, 100]),
        height=600,
        showlegend=False,
        margin=dict(l=80, r=300, t=80, b=80),
    )
    graphJSON_q = json.dumps(fig_q, cls=plotly.utils.PlotlyJSONEncoder)

    drill_sql = """
        SELECT p.subject_id,
               p.gender,
               LEAST(TIMESTAMPDIFF(YEAR, p.dob, MAX(a.admittime)), 91) AS age,
               COUNT(a.hadm_id)                                         AS admissions,
               MAX(a.admission_type)                                    AS last_admission_type,
               MAX(a.hospital_expire_flag)                              AS expired
        FROM   hu_mimiciii_db.patients   p
        JOIN   hu_mimiciii_db.admissions a ON a.subject_id = p.subject_id
        GROUP BY p.subject_id, p.gender, p.dob
        ORDER BY admissions DESC, p.subject_id
        LIMIT 50
    """
    drill_rows = [dict(r) for r in db.session.execute(text(drill_sql)).mappings()]
    drill_df = pd.DataFrame(drill_rows)
    drill_html = Markup(drill_df.to_html(classes='table table-striped table-sm', index=False))

    return render_template(
        'dash_demo.html',
        kpi_rows=kpi_rows,
        graphJSON_a=graphJSON_a,
        graphJSON_b=graphJSON_b,
        graphJSON_c=graphJSON_c,
        graphJSON_q=graphJSON_q,
        drill_html=drill_html,
    )


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500


asgi_app = ASGIMiddleware(app)


import os
from flask_sqlalchemy import SQLAlchemy

DB_URL = 'mysql+pymysql://hu_student:Student123!!!@10.22.12.71:3306/student_pratham_sowjanya_hiren_project_db'

app.config['SQLALCHEMY_DATABASE_URI'] = DB_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
