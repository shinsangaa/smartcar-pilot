"""
[자율주행 AI 자동차 10대 실시간 Kafka 센서 스트리밍 시뮬레이터]
작성: DMDG 출판부
"""

import time
import json
import random
from kafka import KafkaProducer

# 가상의 자율주행차 10대 리스트 (CAR-001 ~ CAR-010)
CAR_IDS = [f"CAR-{i:03d}" for i in range(1, 11)]

# 서울 주요 랜드마크 GPS 좌표 풀 (강남, 잠실, 여의도, 광화문, 판교)
LOCATIONS = [
    {"name": "Seoul-Gangnam", "lat": 37.4979, "lng": 127.0276},
    {"name": "Seoul-Jamsil", "lat": 37.5133, "lng": 127.1001},
    {"name": "Seoul-Yeouido", "lat": 37.5216, "lng": 126.9242},
    {"name": "Seoul-Gwanghwamun", "lat": 37.5760, "lng": 126.9769},
    {"name": "Gyeonggi-Pangyo", "lat": 37.3948, "lng": 127.1119}
]

def generate_sensor_event(car_id):
    loc = random.choice(LOCATIONS)
    lat = loc["lat"] + random.uniform(-0.005, 0.005)
    lng = loc["lng"] + random.uniform(-0.005, 0.005)

    # 40 ~ 115 km/h 다양한 주행 속도 (일부 과속 유발)
    speed = round(random.uniform(40.0, 115.0), 1)
    rpm = int(speed * 30 + random.randint(-150, 200))
    brake = speed < 50.0 and random.random() < 0.3
    steering = round(random.uniform(-15.0, 15.0), 1)

    event = {
        "car_id": car_id,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "speed": speed,
        "rpm": rpm,
        "brake_active": brake,
        "steering_angle": steering,
        "location": loc["name"],
        "latitude": round(lat, 5),
        "longitude": round(lng, 5)
    }
    return event

def run_simulator():
    print("=== [자율주행 AI 차량 10대 실시간 Kafka 스트리밍 시뮬레이터] ===")
    print("  * 목적지: Kafka 브로커 (localhost:9092)")
    print("  * 발행 토픽: smartcar-status")
    print("  * 대상 차량: CAR-001 ~ CAR-010 (총 10대)")

    try:
        producer = KafkaProducer(
            bootstrap_servers=["localhost:9092"],
            value_serializer=lambda v: json.dumps(v).encode("utf-8")
        )
        print("\n[연결 완료] 카프카 브로커에 10대 차량 텔레메트리 스트리밍을 시작합니다. (중단: Ctrl+C)\n")
    except Exception as e:
        print(f"\n[오류] 카프카 브로커에 연결할 수 없습니다: {e}")
        return

    cycle = 0
    try:
        while True:
            cycle += 1
            print(f"--- [플릿 주행 사이클 #{cycle}] 10대 차량 동시 전송 ---")
            for car_id in CAR_IDS:
                packet = generate_sensor_event(car_id)
                producer.send("smartcar-status", packet)
                status = "🚨 과속" if packet["speed"] > 100 else "🟢 정상"
                print(f"  [{packet['car_id']}] 시속: {packet['speed']:>5.1f} km/h ({status}) | RPM: {packet['rpm']:>4} | 위치: {packet['location']}")

            producer.flush()
            time.sleep(2.0)  # 2초마다 10대 패킷 전송
    except KeyboardInterrupt:
        producer.close()
        print("\n[알림] 시뮬레이터가 안전하게 종료되었습니다.")

if __name__ == "__main__":
    run_simulator()
