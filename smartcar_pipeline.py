"""
[자율주행 AI 자동차 실시간 스트리밍 파이프라인 엔진]
Kafka Consumer -> Data Validator -> HiveServer2 / HDFS Auto Loader
작성: DMDG 출판부
"""

import json
import time
from kafka import KafkaConsumer
from pyhive import hive

KAFKA_TOPIC = "smartcar-status"
KAFKA_SERVERS = ["localhost:9092"]
HIVE_HOST = "localhost"
HIVE_PORT = 10000

def run_pipeline():
    print("=== [자율주행 AI 자동차 실시간 레이크하우스 파이프라인] ===", flush=True)
    print(f"  * 수집 원천: Apache Kafka ({KAFKA_SERVERS}, 토픽: {KAFKA_TOPIC})", flush=True)
    print(f"  * 적재 대상: Apache HiveServer2 ({HIVE_HOST}:{HIVE_PORT})", flush=True)

    # 1. Hive 데이터베이스 연결
    print("\n[1단계] Hive Server2 데이터베이스 세션 연결 중...", flush=True)
    try:
        hive_conn = hive.Connection(host=HIVE_HOST, port=HIVE_PORT, username="hive")
        cursor = hive_conn.cursor()
        print("[연결 성공] Hive Server2 세션이 안정적으로 수립되었습니다!", flush=True)
    except Exception as e:
        print(f"[연결 실패] Hive Server2에 연결할 수 없습니다: {e}", flush=True)
        print("💡 팁: 'docker ps'로 hive-server 컨테이너가 켜져 있는지 확인하세요.", flush=True)
        return

    # 2. 카프카 컨슈머 구독 시작
    print("\n[2단계] 카프카 브로커 컨슈머 구독 시작...", flush=True)
    try:
        consumer = KafkaConsumer(
            KAFKA_TOPIC,
            bootstrap_servers=KAFKA_SERVERS,
            auto_offset_reset="latest",
            enable_auto_commit=True,
            group_id="smartcar-pipeline-group",
            value_deserializer=lambda m: json.loads(m.decode("utf-8"))
        )
    except Exception as e:
        print(f"[카프카 연결 실패]: {e}", flush=True)
        return

    print("\n[파이프라인 가동 완료] 자율주행차 텔레메트리 패킷 수신 대기 중... (중단: Ctrl+C)\n", flush=True)

    packet_count = 0
    try:
        for msg in consumer:
            packet_count += 1
            car_data = msg.value

            # 데이터 무결성 검증 및 파싱
            car_id = car_data.get("car_id", "UNKNOWN")
            speed = float(car_data.get("speed", 0.0))
            rpm = int(car_data.get("rpm", 0))
            location = car_data.get("location", "SEOUL")
            ev_time = car_data.get("timestamp", time.strftime("%Y-%m-%d %H:%M:%S"))

            # Hive 테이블로 자동 INSERT 실행
            insert_sql = f"""
            INSERT INTO TABLE smartcar_logs
            VALUES ('{car_id}', {speed}, {rpm}, '{location}', '{ev_time}')
            """
            cursor.execute(insert_sql)
            print(f"[#{packet_count} Hive 적재 성공] {ev_time} | 차번: {car_id:<7} | 속도: {speed:>5.1f} km/h | RPM: {rpm:>4} | 위치: {location}", flush=True)

    except KeyboardInterrupt:
        print("\n\n[알림] 사용자에 의해 파이프라인이 안전하게 정지되었습니다.", flush=True)
    finally:
        cursor.close()
        hive_conn.close()
        consumer.close()
        print("파이프라인 리소스가 안전하게 정리되었습니다.", flush=True)

if __name__ == "__main__":
    run_pipeline()
