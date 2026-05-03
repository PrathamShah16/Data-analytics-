-- Dashboard summary: all 5 KPIs as the dashboard sees them
USE student_pratham_sowjanya_hiren_project_db;

SELECT kpi_id,
       kpi_name,
       kpi_value,
       threshold_status,
       last_updated
FROM   dashboard_kpi_summary
ORDER BY kpi_id;
