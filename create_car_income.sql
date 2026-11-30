CREATE EXTERNAL TABLE IF NOT EXISTS car_income (
    car_num STRING,
    sex STRING,
    age INT,
    marriage STRING,
    region STRING,
    job STRING,
    capacity INT,
    year INT,
    type STRING,
    income INT
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '|'
STORED AS TEXTFILE
LOCATION '/smartcar/data/income'
TBLPROPERTIES ("skip.header.line.count"="1");

SELECT car_num, sex, age, capacity, year, income FROM car_income LIMIT 5;
