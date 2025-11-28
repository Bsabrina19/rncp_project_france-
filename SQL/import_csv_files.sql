USE rncp_project_sql;

-- === 1. Create staging tables ===

CREATE TABLE Mortality_stage (
    Country VARCHAR(100),
    Year INT,
    cause VARCHAR(255),
    Sex VARCHAR(10),
    all_ages INT,
    age_0 INT, age_1 INT, age_2 INT, age_3 INT, age_4 INT,
    age_5_9 INT, age_10_14 INT, age_15_19 INT, age_20_24 INT,
    age_25_29 INT, age_30_34 INT, age_35_39 INT, age_40_44 INT,
    age_45_49 INT, age_50_54 INT, age_55_59 INT, age_60_64 INT,
    age_65_69 INT, age_70_74 INT, age_75_79 INT, age_80_84 INT,
    age_85_89 INT, age_90_94 INT, age_95_over INT, age_unspecified INT
);

CREATE TABLE Population_stage (
    Country VARCHAR(100),
    Year INT,
    Sex VARCHAR(10),
    pall_ages INT,
    p0 INT, p1 INT, p2 INT, p3 INT, p4 INT,
    p5_9 INT, p10_14 INT, p15_19 INT, p20_24 INT,
    p25_29 INT, p30_34 INT, p35_39 INT, p40_44 INT,
    p45_49 INT, p50_54 INT, p55_59 INT, p60_64 INT,
    p65_69 INT, p70_74 INT, p75_79 INT, p80_84 INT,
    p85_89 INT, p90_94 INT, p95_over INT, punspecified INT
);

CREATE TABLE HDI_stage (
    Country VARCHAR(100),
    Year INT,
    HDI FLOAT
);

CREATE TABLE Health_expenditure_stage (
    Country VARCHAR(100),
    Year INT,
    HealthExpenditurePerCapita FLOAT
);

-- === 2. Load CSVs into staging ===

LOAD DATA LOCAL INFILE 'C:/Users/sabri/Desktop/Formation-data/project/RNCP_project/csv_clean/mortality_aligned.csv'
INTO TABLE Mortality_stage
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/sabri/Desktop/Formation-data/project/RNCP_project/csv_clean/population_aligned.csv'
INTO TABLE Population_stage
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/sabri/Desktop/Formation-data/project/RNCP_project/csv_clean/hdi_aligned.csv'
INTO TABLE HDI_stage
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/sabri/Desktop/Formation-data/project/RNCP_project/csv_clean/health_exp_aligned.csv'
INTO TABLE Health_expenditure_stage
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

-- === 3. Populate CountryYear (union of all staging tables) ===

INSERT INTO CountryYear (Country, Year)
SELECT DISTINCT Country, Year FROM Mortality_stage
UNION
SELECT DISTINCT Country, Year FROM Population_stage
UNION
SELECT DISTINCT Country, Year FROM HDI_stage
UNION
SELECT DISTINCT Country, Year FROM Health_expenditure_stage
ON DUPLICATE KEY UPDATE cy_id = cy_id;

-- === 4. Insert into final tables ===

-- Mortality
INSERT INTO Mortality (cy_id, cause, Sex, all_ages, age_0, age_1, age_2, age_3, age_4, age_5_9, age_10_14, age_15_19, age_20_24,
                       age_25_29, age_30_34, age_35_39, age_40_44, age_45_49, age_50_54, age_55_59, age_60_64, age_65_69, age_70_74,
                       age_75_79, age_80_84, age_85_89, age_90_94, age_95_over, age_unspecified)
SELECT cy.cy_id, m.cause, m.Sex, m.all_ages, m.age_0, m.age_1, m.age_2, m.age_3, m.age_4, m.age_5_9, m.age_10_14, m.age_15_19, m.age_20_24,
       m.age_25_29, m.age_30_34, m.age_35_39, m.age_40_44, m.age_45_49, m.age_50_54, m.age_55_59, m.age_60_64, m.age_65_69, m.age_70_74,
       m.age_75_79, m.age_80_84, m.age_85_89, m.age_90_94, m.age_95_over, m.age_unspecified
FROM Mortality_stage m
JOIN CountryYear cy ON cy.Country = m.Country AND cy.Year = m.Year;

-- Population
INSERT INTO Population (cy_id, Sex, pall_ages, p0, p1, p2, p3, p4, p5_9, p10_14, p15_19, p20_24,
                        p25_29, p30_34, p35_39, p40_44, p45_49, p50_54, p55_59, p60_64, p65_69, p70_74,
                        p75_79, p80_84, p85_89, p90_94, p95_over, punspecified)
SELECT cy.cy_id, p.Sex, p.pall_ages, p.p0, p.p1, p.p2, p.p3, p.p4, p.p5_9, p.p10_14, p.p15_19, p.p20_24,
       p.p25_29, p.p30_34, p.p35_39, p.p40_44, p.p45_49, p.p50_54, p.p55_59, p.p60_64, p.p65_69, p.p70_74,
       p.p75_79, p.p80_84, p.p85_89, p.p90_94, p.p95_over, p.punspecified
FROM Population_stage p
JOIN CountryYear cy ON cy.Country = p.Country AND cy.Year = p.Year;

-- HDI
INSERT INTO HDI (cy_id, HDI)
SELECT cy.cy_id, h.HDI
FROM HDI_stage h
JOIN CountryYear cy ON cy.Country = h.Country AND cy.Year = h.Year;

-- Health expenditure
INSERT INTO Health_expenditure (cy_id, HealthExpenditurePerCapita)
SELECT cy.cy_id, h.HealthExpenditurePerCapita
FROM Health_expenditure_stage h
JOIN CountryYear cy ON cy.Country = h.Country AND cy.Year = h.Year;

-- === 5. Drop staging tables ===

DROP TABLE Mortality_stage;
DROP TABLE Population_stage;
DROP TABLE HDI_stage;
DROP TABLE Health_expenditure_stage;

