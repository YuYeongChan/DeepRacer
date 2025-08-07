import math

def reward_function(params):
    """
    8초 이내 랩타임을 목표로 속도를 극대화하고
    공격적인 코너링을 유도하는 보상 함수.
    """
    # -------------- 파라미터 추출 --------------
    distance_from_center = params["distance_from_center"]
    track_width = params["track_width"]
    speed = params["speed"]                # m/s
    steering = abs(params["steering_angle"]) # degrees
    progress = params["progress"]          # %
    all_wheels_on_track = params["all_wheels_on_track"]
    steps = params["steps"]

    # -------------- 0) 트랙 이탈 즉시 종료 --------------
    # 모든 바퀴가 트랙 위에 있어야 함
    if not all_wheels_on_track:
        return 1e-3

    # -------------- 1) 중앙 유지 보상 (조건 완화) --------------
    # 기존보다 더 넓은 영역을 허용하여 코너 공략을 쉽게 함
    marker_1 = 0.25 * track_width
    marker_2 = 0.5 * track_width
    
    if distance_from_center <= marker_1:
        center_reward = 1.0
    elif distance_from_center <= marker_2:
        center_reward = 0.5
    else:
        center_reward = 1e-3 # 중앙에서 너무 벗어나면 감점

    # -------------- 2) 속도 보상 (대폭 강화) --------------
    # 속도를 가장 중요한 요소로 평가
    MAX_SPEED = 3.2
    
    # 속도가 빠를수록 보상을 기하급수적으로 증가 (제곱)
    speed_reward = (speed / MAX_SPEED) ** 2
    
    # 특히 최고 속도에 도달했을 때 추가 보너스
    if speed >= MAX_SPEED:
        speed_reward += 1.0

    # -------------- 3) 조향 패널티 (완화) --------------
    # 부드러운 주행을 유도하되, 빠른 코너링을 위한 급격한 조향은 어느 정도 허용
    steering_penalty = 1.0
    if steering > 22: # 한계치에 가까운 조향에만 약한 패널티
        steering_penalty = 0.9

    # -------------- 4) 완주 보너스 (매우 중요) --------------
    # 100% 완주 시 매우 큰 보상을 주어 다른 모든 것을 감수하고 완주하도록 유도
    if progress == 100:
        # 적은 step으로 완주할수록 보너스 증가 (빠른 랩타임 유도)
        # 15 steps/sec 가정 시, 8초 = 120 steps
        completion_bonus = 50000 / steps 
        return float(completion_bonus)
    
    # -------------- 5) 최종 보상 계산 --------------
    # 속도 보상의 가중치를 가장 높게 설정 (속도 70%, 중앙 30%)
    reward = (0.7 * speed_reward + 0.3 * center_reward) * steering_penalty
    
    return float(max(reward, 1e-3))