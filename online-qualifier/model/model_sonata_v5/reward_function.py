import math

def reward_function(params):
    distance = params["distance_from_center"]
    track_width = params["track_width"]
    speed = params["speed"]
    steering = abs(params["steering_angle"])
    progress = params["progress"]
    is_offtrack = params["is_offtrack"]

    if is_offtrack:
        return 1e-3

    # 중앙 유지 보상 (가우시안 완화 버전)
    marker = 0.5 * track_width
    center_reward = math.exp(-2.0 * (distance / marker) ** 2)

    # 속도 보상: 2.8 이상을 기준으로 보상 강화
    if speed >= 3.0:
        speed_reward = 1.2  # 최고 보상
    elif speed >= 2.8:
        speed_reward = 1.0
    elif speed >= 2.4:
        speed_reward = 0.7
    else:
        speed_reward = 0.3

    # 과도한 조향 패널티
    if steering > 20:
        steering_penalty = 0.6
    elif steering > 12:
        steering_penalty = 0.85
    else:
        steering_penalty = 1.0

    # 진행률 기반 보너스
    progress_bonus = 1.0 + 0.3 * (progress / 100.0)

    # 최종 보상 조합 (속도 가중치 ↑)
    reward = (
        0.5 * speed_reward +
        0.3 * center_reward
    ) * steering_penalty * progress_bonus

    return float(max(reward, 1e-3))