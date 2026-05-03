-- Show all indexes on local project tables (proves indexing was implemented)
USE student_pratham_sowjanya_hiren_project_db;

SELECT table_name,
       index_name,
       column_name,
       seq_in_index
FROM   information_schema.statistics
WHERE  table_schema = 'student_pratham_sowjanya_hiren_project_db'
ORDER BY table_name, index_name, seq_in_index;
