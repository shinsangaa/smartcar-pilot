"""
[자율주행 AI 자동차 Kafka 스트리밍 프로듀서 & 컨슈머 검증 스크립트]
작성: DMDG 출판부
"""

import json
import time
from kafka import KafkaConsumer, KafkaProducer

TOPIC_NAME = "smartcar-status"
BOOTSTRAP_SERVERS = ["localhost:9092"]

def test_producer():
    print(f"--- 1. Kafka Producer 메시지 발행 시작 (토픽: {TOPIC_NAME}) ---")
    producer = KafkaProducer(
        bootstrap_servers=BOOTSTRAP_SERVERS,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )

    test_data = {
        "car_id": "CAR-001",
        "speed": 85.5,
        "rpm": 2500,
        "location": "Seoul-Gangnam",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }

    future = producer.send(TOPIC_NAME, test_data)
    producer.flush()
    record_metadata = future.get(timeout=10)
    print(f"[성공] 메시지 전송 완료!")
    print(f"  * 토픽: {record_metadata.topic}")
    print(f"  * 파티션: {record_metadata.partition}")
    print(f"  * 오프셋 번호: {record_metadata.offset}")
    producer.close()

def test_consumer():
    print(f"\n--- 2. Kafka Consumer 메시지 수신 테스트 ---")
    consumer = KafkaConsumer(
        TOPIC_NAME,
        bootstrap_servers=BOOTSTRAP_SERVERS,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        consumer_timeout_ms=5000,
        value_deserializer=lambda x: json.loads(x.decode("utf-8")),
    )

    msg_count = 0
    for message in consumer:
        msg_count += 1
        print(f"[수신 성공 #{msg_count}] 오프셋({message.offset}): {message.value}")
        if msg_count >= 1:
            break

    consumer.close()
    if msg_count > 0:
        print("[최종 결과] 카프카 브로커 연동 상태: 100% 정상 작동 완료!")
    else:
        print("[경고] 수신된 메시지가 없습니다.")

if __name__ == "__main__":
    test_producer()
    test_consumer()
