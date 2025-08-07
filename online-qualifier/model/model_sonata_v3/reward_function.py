import math

def reward_function(params):
    """
    Reward sharp enough to push for <9 s laps
    while still keeping the car safely on‑track.
    Works with single front camera & continuous action space.
    """
    # -------------- 파라미터 추출 --------------
    distance = params["distance_from_center"]
    track_width = params["track_width"]
    speed = params["speed"]                # m/s
    steering = abs(params["steering_angle"])  # degrees
    progress = params["progress"]          # %
    is_offtrack = params["is_offtrack"]

    # -------------- 0) 트랙 이탈 즉시 종료 --------------
    if is_offtrack:
        return 1e-3

    # -------------- 1) 중앙 유지 (가우시안) --------------
    # 트랙 폭 1.07 m 기준, 반폭의 45% 지점부터 급격히 감점
    sigma = 0.45 * track_width
    center_reward = math.exp(- (distance ** 2) / (2 * (sigma ** 2)))

    # -------------- 2) 속도 보상 --------------
    MAX_SPEED = 3.2
    MIN_TARGET = 1.2          # 너무 느린 속도 억제
    # 선형 구간: 1.2 → 3.2 m/s 사이에서 0→1 스케일
    speed_reward = (speed - MIN_TARGET) / (MAX_SPEED - MIN_TARGET)
    speed_reward = max(0.0, min(speed_reward, 1.0))
    speed_reward = speed_reward ** 1.5  # 빠른 속도일수록 더 강한 보상

    # -------------- 3) 과도 조향 패널티 --------------
    steering_penalty = 1.0
    if steering > 20:         # 급격한 꺾기
        steering_penalty = 0.8
    elif steering > 12:       # 완만 이상
        steering_penalty = 0.9

    # -------------- 4) 진행률 보너스 --------------
    # 100 % 도달 시 +20 % 가산
    progress_bonus = 1.0 + 0.4 * (progress / 100.0)

    # -------------- 5) 가중 합산 --------------
    # 가중치: 중앙 40 %, 속도 40 %, 진행 20 %
    reward = (
        0.4 * center_reward +
        0.4 * speed_reward
    ) * steering_penalty * progress_bonus

    # 안전 장치: 음수 방지
    return float(max(reward, 1e-3))