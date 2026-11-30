"""
[실시간 Kafka 센서 스트림 수신 및 GPS 이상치 정제 파이프라인]
파일명: smartcar_kafka_gps_clean.py
작성: DMDG 출판부
"""

import sys
import json
from kafka import KafkaConsumer

# 서울 및 수도권 정상 주행 지리 경계 (Bounding Box)
LAT_MIN, LAT_MAX = 37.35, 37.75
LNG_MIN, LNG_MAX = 126.80, 127.25

def is_valid_gps(lat, lng):
    """수신된 실시간 위도·경도 좌표의 유효성을 실시간 검증합니다."""
    if lat is None or lng is None:
        return False, "NULL 좌표 결측"
    if lat == 0.0 and lng == 0.0:
        return False, "지하차도/터널 센서 두절 (0.0, 0.0)"
    if not (LAT_MIN <= lat <= LAT_MAX and LNG_MIN <= lng <= LNG_MAX):
        return False, f"수도권 경계 이탈 비정상 좌표 ({lat:.4f}, {lng:.4f})"
    return True, "정상 수도권 지리 좌표"

def start_realtime_gps_cleaner(max_messages=20):
    print("=== [실시간 Kafka 스트리밍 자율주행 GPS 데이터 정제 파이프라인] ===")
    print(f"  * 구독 대상: Kafka 브로커 (localhost:9092)")
    print(f"  * 수신 토픽: smartcar-status (10대 플릿 실시간 텔레메트리)")
    print(f"  * 수도권 유효 Bounding Box: 위도({LAT_MIN} ~ {LAT_MAX}), 경도({LNG_MIN} ~ {LNG_MAX})")
    print("[*] 카프카 브로커에 연결하여 실시간 차량 패킷을 대기합니다... (중단: Ctrl+C)\n")

    try:
        consumer = KafkaConsumer(
            "smartcar-status",
            bootstrap_servers=["localhost:9092"],
            auto_offset_reset="latest",
            value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            consumer_timeout_ms=10000
        )
    except Exception as e:
        print(f"[오류] 카프카 브로커에 연결할 수 없습니다: {e}")
        return

    received_count = 0
    clean_count = 0
    filtered_count = 0

    try:
        for message in consumer:
            received_count += 1
            data = message.value
            car_id = data.get("car_id", "UNKNOWN")
            lat = data.get("latitude", 0.0)
            lng = data.get("longitude", 0.0)
            speed = data.get("speed", 0.0)
            location = data.get("location", "알 수 없음")
            ts = data.get("timestamp", "")

            valid, reason = is_valid_gps(lat, lng)

            if valid:
                clean_count += 1
                print(f"🟢 [정제 통과] {car_id} | 위도:{lat:>8.5f}, 경도:{lng:>9.5f} | 시속 {speed:>5.1f} km/h | {location} ({ts})")
            else:
                filtered_count += 1
                print(f"🚨 [노이즈 차단] {car_id} | 사유: {reason} | 수신값: ({lat}, {lng})")

            if max_messages and received_count >= max_messages:
                break
    except KeyboardInterrupt:
        print("\n[알림] 사용자에 의해 정제 파이프라인이 중단되었습니다.")
    finally:
        consumer.close()

    print("\n" + "=" * 65)
    print("📊 [실시간 GPS 정제 파이프라인 처리 통계]")
    print(f"  - 총 수신 텔레메트리: {received_count}건")
    print(f"  - 3D 궤적 승인 완료: {clean_count}건")
    print(f"  - 차단된 센서 이상치: {filtered_count}건")
    quality = (clean_count / received_count * 100) if received_count > 0 else 0
    print(f"  - GPS 데이터 신뢰도(Quality Score): {quality:.1f}%")
    print("=" * 65)

if __name__ == "__main__":
    limit = None if len(sys.argv) > 1 and sys.argv[1] == "all" else 20
    start_realtime_gps_cleaner(max_messages=limit)
