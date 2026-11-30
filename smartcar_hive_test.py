"""
[자율주행 AI 자동차 Hive Server2 원격 연동 검증 스크립트]
작성: DMDG 출판부
"""

import time
from pyhive import hive

HIVE_HOST = "localhost"
HIVE_PORT = 10000

def test_hive_connection():
    print(f"--- 1. Hive Server2 ({HIVE_HOST}:{HIVE_PORT}) 연동 테스트 시작 ---")

    # SASL PLAIN 기본 인증 프로토콜을 사용하여 안정적으로 연결
    try:
        conn = hive.Connection(host=HIVE_HOST, port=HIVE_PORT, username="hive")
        cursor = conn.cursor()
        print("[연결 성공] Hive Server2와의 세션이 수립되었습니다.")

        # 1. 데이터베이스 목록 조회
        print("\n--- 2. 데이터베이스 카탈로그 조회 (SHOW DATABASES) ---")
        cursor.execute("SHOW DATABASES")
        dbs = cursor.fetchall()
        for db in dbs:
            print(f"  * Database: {db[0]}")

        # 2. 자율주행차 테이블 생성 (없으면 생성)
        print("\n--- 3. 자율주행차 테이블 스키마 준비 (smartcar_logs) ---")
        create_sql = """
        CREATE TABLE IF NOT EXISTS smartcar_logs (
            car_id STRING,
            speed DOUBLE,
            rpm INT,
            location STRING,
            event_time STRING
        )
        ROW FORMAT DELIMITED
        FIELDS TERMINATED BY ','
        STORED AS TEXTFILE
        """
        cursor.execute(create_sql)
        print("[완료] 테이블 'smartcar_logs'가 준비되었습니다.")

        # 3. 테이블 목록 조회
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"[테이블 목록] {[t[0] for t in tables]}")

        cursor.close()
        conn.close()
        print("\n[최종 결과] 하이브 웨어하우스 엔진: 100% 정상 작동 완료!")

    except Exception as e:
        print(f"[연결 실패] 에러 내용: {e}")
        print("팁: Hive Server 컨테이너가 완전히 부팅될 때까지 약 1분 정도 기다린 후 다시 실행하세요.")

if __name__ == "__main__":
    test_hive_connection()
