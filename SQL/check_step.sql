USE rncp_project_sql;

SELECT * FROM Mortality LIMIT 20;
SELECT * FROM Population LIMIT 20;
SELECT * FROM HDI LIMIT 20;
SELECT * FROM Health_expenditure LIMIT 20;
SELECT * FROM CountryYear LIMIT 20;


SELECT 'CountryYear' AS table_name, COUNT(*) AS total_rows FROM CountryYear
UNION ALL
SELECT 'Mortality', COUNT(*) FROM Mortality
UNION ALL
SELECT 'Population', COUNT(*) FROM Population
UNION ALL
SELECT 'HDI', COUNT(*) FROM HDI
UNION ALL
SELECT 'Health_expenditure', COUNT(*) FROM Health_expenditure;

