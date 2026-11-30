-- 1. 고객 소득 예측용 차량 제원 테이블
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

-- 2. 20만 건 주행 사고 센서 특성 테이블
CREATE EXTERNAL TABLE IF NOT EXISTS car_incident (
    wea INT,
    temp INT,
    hum INT,
    arr_car INT,
    time_slot INT,
    acci_area INT,
    drv_cond INT,
    inn_cond INT,
    car_spd INT,
    stee_ang INT,
    acci_pos INT
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/smartcar/data/incident'
TBLPROPERTIES ("skip.header.line.count"="1");

-- 3. 테이블 정상 적재 검증
SELECT 'car_income' AS tbl_name, count(*) AS total_rows FROM car_income
UNION ALL
SELECT 'car_incident' AS tbl_name, count(*) AS total_rows FROM car_incident;
