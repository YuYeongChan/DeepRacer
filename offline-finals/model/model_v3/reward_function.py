import math
def reward_function(params):

    # 안전한 파라미터 접근
    all_wheels_on = params.get('all_wheels_on', True)
    distance_from_center = params.get('distance_from_center', 0.0)
    track_width = params.get('track_width', 1.0)
    speed = params.get('speed', 0.0)
    steering = abs(params.get('steering_angle', 0.0))
    heading = params.get('heading', 0.0)
    waypoints = params.get('waypoints', [])
    closest_waypoints = params.get('closest_waypoints', [0, 1])
    
    if not all_wheels_on:
        return -100

    # 중앙선 보상
    center_bonus = 1.0 - (distance_from_center / (track_width / 2))
    reward = 1.0 * center_bonus

    # 트랙 방향 계산
    try:
        prev = waypoints[closest_waypoints[0]]
        nex = waypoints[closest_waypoints[1]]
        track_dir = math.degrees(math.atan2(nex[1] - prev[1], nex[0] - prev[0]))
        diff = abs(track_dir - heading)
        if diff > 180:
            diff = 360 - diff
    except:
        diff = 0.0

    # 직선 구간 속도 보상
    if diff < 5.0:
        if speed > 2.0:
            reward *= (speed / 2.0 * 1.5)
        else:
            reward *= (speed / 2.0)
    else:
        if speed > 1.2:
            reward *= (speed / 1.2 * 1.5)
        else:
            reward *= 0.1

    # 과한 조향 감점
    if steering > 15:
        reward *= 0.7

    return float(reward)