-- Re-run the stored procedure: recomputes all 5 KPIs atomically
USE student_pratham_sowjanya_hiren_project_db;

CALL refresh_all_kpis();
