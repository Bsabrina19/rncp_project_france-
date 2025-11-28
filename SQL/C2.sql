USE rncp_project_sql;

-- Create a view to store deaths distribution by sex
CREATE VIEW DeathsBySex AS
SELECT 
    cy.Country,              -- Select country name
    cy.Year,                 -- Select year
    m.sex,                   -- Select sex directly from Mortality
    
    -- Aggregate total deaths across all age groups
    SUM(m.all_ages) AS total_deaths

FROM CountryYear cy
-- Join Mortality table to get deaths and sex
JOIN Mortality m ON cy.cy_id = m.cy_id

-- Restrict to valid records (exclude corrupted entries)
WHERE m.all_ages IS NOT NULL

-- Group by country, year, and sex to get distribution
GROUP BY cy.Country, cy.Year, m.sex;


SELECT * FROM DeathsBySex LIMIT 20;





--  Men tend to die younger than women

-- Create a view that calculates normalized death rates per 100k inhabitants
-- and expresses them as percentages by sex and age category.
CREATE VIEW DeathsByAgeSexPercentages AS
WITH AgeGroups AS (
    SELECT
        cy.Country,         -- Country name
        cy.Year,            -- Year of observation
        m.Sex,              -- Sex (Male/Female)

        -- Sum of deaths for younger age groups (5–9 to 30–34)
        (m.age_5_9 + m.age_10_14 + m.age_15_19 +
         m.age_20_24 + m.age_25_29 + m.age_30_34) AS younger_deaths,

        -- Sum of deaths for older age groups (60+)
        (m.age_60_64 + m.age_65_69 + m.age_70_74 +
         m.age_75_79 + m.age_80_84 + m.age_85_89 +
         m.age_90_94 + m.age_95_over) AS older_deaths,

        -- Total population (all ages) used for normalization
        p.pall_ages AS total_pop
    FROM CountryYear cy
    JOIN Mortality m ON cy.cy_id = m.cy_id
    JOIN Population p ON p.cy_id = cy.cy_id AND p.Sex = m.Sex
    WHERE m.all_ages IS NOT NULL
),
Normalized AS (
    SELECT
        Country,
        Year,
        Sex,
        -- Normalize younger deaths per 100k inhabitants
        (younger_deaths * 100000.0) / total_pop AS younger_rate_per_100k,
        -- Normalize older deaths per 100k inhabitants
        (older_deaths * 100000.0) / total_pop AS older_rate_per_100k
    FROM AgeGroups
),
Aggregated AS (
    -- Aggregate normalized rates by sex and age category
    SELECT
        Sex,
        'Younger' AS Age_Category,
        SUM(younger_rate_per_100k) AS rate_per_100k
    FROM Normalized
    GROUP BY Sex
    UNION ALL
    SELECT
        Sex,
        'Older' AS Age_Category,
        SUM(older_rate_per_100k) AS rate_per_100k
    FROM Normalized
    GROUP BY Sex
),
Percentages AS (
    -- Calculate percentages within each age category
    SELECT
        Sex,
        Age_Category,
        rate_per_100k,
        ROUND(rate_per_100k * 100.0 / SUM(rate_per_100k) OVER (PARTITION BY Age_Category), 2) AS Percentage
    FROM Aggregated
)
-- Final output with readable labels
SELECT
    CONCAT(Sex, ' (', Age_Category, ')') AS Label,
    Percentage
FROM Percentages
ORDER BY CASE CONCAT(Sex, ' (', Age_Category, ')')
    WHEN 'Female (Younger)' THEN 1
    WHEN 'Male (Younger)' THEN 2
    WHEN 'Female (Older)' THEN 3
    WHEN 'Male (Older)' THEN 4
END;

SELECT * FROM DeathsByAgeSexPercentages;

-- total death per year 

-- Create a view that calculates the total deaths per year
CREATE VIEW DeathsPerYear AS
SELECT
    cy.Year,                                -- Year of observation
    SUM(m.all_ages) AS Total_deaths         -- Sum of all deaths across ages
FROM CountryYear cy
JOIN Mortality m ON cy.cy_id = m.cy_id
WHERE m.all_ages IS NOT NULL
GROUP BY cy.Year
ORDER BY cy.Year;

SELECT * FROM DeathsPerYear; 

-- total death per 100k by country 

-- Create a view that calculates total deaths per year per country,
-- normalized per 100k inhabitants (so countries are comparable).
CREATE VIEW DeathsPerYearByCountry AS
SELECT
    cy.Country,                           -- Country name
    cy.Year,                              -- Year of observation

    -- Raw total deaths (sum of all ages)
    SUM(m.all_ages) AS Total_deaths,

    -- Normalized deaths per 100k inhabitants
    ROUND(
        (SUM(m.all_ages) * 100000.0) / SUM(p.pall_ages), 2
    ) AS Deaths_per_100k
FROM CountryYear cy
JOIN Mortality m ON cy.cy_id = m.cy_id
JOIN Population p ON p.cy_id = cy.cy_id
WHERE m.all_ages IS NOT NULL
GROUP BY cy.Country, cy.Year
ORDER BY cy.Country, cy.Year;

SELECT * FROM DeathsPerYearByCountry;

-- total death by country per 100k

-- Create a view that calculates total deaths by country
-- across the entire period, normalized per 100k inhabitants.
CREATE VIEW TotalDeathsByCountry AS
SELECT
    cy.Country,                           -- Country name

    -- Raw total deaths (sum of all ages, all years)
    SUM(m.all_ages) AS Total_deaths,

    -- Normalized deaths per 100k inhabitants
    ROUND(
        (SUM(m.all_ages) * 100000.0) / SUM(p.pall_ages), 2
    ) AS Deaths_per_100k
FROM CountryYear cy
JOIN Mortality m ON cy.cy_id = m.cy_id
JOIN Population p ON p.cy_id = cy.cy_id
WHERE m.all_ages IS NOT NULL
GROUP BY cy.Country
ORDER BY cy.Country;

-- Show the top 20 countries with the highest normalized death rates
SELECT
    Country,
    Total_deaths,
    Deaths_per_100k
FROM TotalDeathsByCountry
ORDER BY Deaths_per_100k DESC
LIMIT 20;



-- Older age groups show significantly higher mortality from non-communicable diseases
