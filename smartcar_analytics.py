"""
[자율주행 AI 자동차 HiveQL 5대 핵심 지표 분석 엔진]
작성: DMDG 출판부
"""

import pandas as pd
from pyhive import hive

def run_analytics():
    print("=== [HiveQL] 자율주행차 운행 빅데이터 분석 시작 ===")
    conn = hive.Connection(host="localhost", port=10000, username="hive")

    # 1. 차량별 속도 및 과속 지표 분석
    q1 = """
    SELECT car_id, ROUND(AVG(speed), 2) AS avg_speed, MAX(speed) AS max_speed, COUNT(*) AS cnt
    FROM smartcar_logs
    GROUP BY car_id
    ORDER BY max_speed DESC
    """
    df1 = pd.read_sql(q1, conn)
    print("\n[지표 1: 차량별 평균 및 최고 속도 (과속 분석)]")
    print(df1)

    # 2. RPM 과회전 이상 차량 분석
    q2 = """
    SELECT car_id, speed, rpm, location, event_time
    FROM smartcar_logs
    WHERE rpm >= 4000
    ORDER BY rpm DESC
    LIMIT 5
    """
    df2 = pd.read_sql(q2, conn)
    print("\n[지표 2: RPM 4000 이상 엔진 과회전 위험 차량]")
    print(df2)

    # 3. 지역별 평균 주행 속도
    q3 = """
    SELECT location, ROUND(AVG(speed), 2) AS avg_speed, COUNT(*) AS traffic_cnt
    FROM smartcar_logs
    GROUP BY location
    ORDER BY avg_speed ASC
    """
    df3 = pd.read_sql(q3, conn)
    print("\n[지표 3: 지역별 평균 주행 속도 및 교통량]")
    print(df3)

    conn.close()
    print("\n=== 분석 완료! ===")

if __name__ == "__main__":
    run_analytics()
