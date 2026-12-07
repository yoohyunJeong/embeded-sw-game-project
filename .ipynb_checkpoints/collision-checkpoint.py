import numpy as np


class WallCollisionHandler:
    def __init__(
        self,
        collision_map,
        wall_value=220,
        car_radius=8.0,
        bounce_power=0.85,
        bounce_friction=6.0,
    ):
        self.collision_map = collision_map
        self.map_height, self.map_width = collision_map.shape
        self.wall_value = wall_value
        self.bounce_power = bounce_power          # 벽에 부딪혔을 때 튕겨나는 세기
        self.bounce_friction = bounce_friction    # 튕겨난 뒤 속도가 줄어드는 정도

        # 차량 중심에서 반지름만큼 떨어진 테두리 12방향 검사 지점 (30도 간격)
        self.edge_check_points = []
        for degree in range(0, 360, 30):
            angle_rad = np.radians(degree)
            offset_x = np.cos(angle_rad) * car_radius
            offset_y = np.sin(angle_rad) * car_radius
            self.edge_check_points.append((offset_x, offset_y))

        # 벽에 부딪힌 뒤 여러 프레임에 걸쳐 밀려나는 속도
        self.bounce_speed_x = 0.0
        self.bounce_speed_y = 0.0

    def is_wall_pixel(self, x, y):
        pixel_x = int(round(x))
        pixel_y = int(round(y))
        if pixel_x < 0 or pixel_y < 0 or pixel_x >= self.map_width or pixel_y >= self.map_height:
            return True
        return self.collision_map[pixel_y, pixel_x] == self.wall_value

    def check_wall_hit(self, car_x, car_y):
        hit_count = 0
        push_x = 0.0
        push_y = 0.0

        # 차량 테두리 12개 점이 벽에 닿았는지 검사
        for offset_x, offset_y in self.edge_check_points:
            if self.is_wall_pixel(car_x + offset_x, car_y + offset_y):
                hit_count += 1
                # 벽이 닿은 방향의 반대쪽(트랙 안쪽)으로 밀어내는 방향 누적
                push_x -= offset_x
                push_y -= offset_y

        # 테두리와 중심 모두 벽에 닿지 않았으면 충돌 없음
        if hit_count == 0 and not self.is_wall_pixel(car_x, car_y):
            return False, 0.0, 0.0

        # 밀어내는 방향 벡터의 길이를 1로 맞춤 (순수 방향만 남김)
        length = np.hypot(push_x, push_y)
        if length > 0:
            return True, push_x / length, push_y / length

        return True, 0.0, 0.0

    def apply_remaining_bounce(self, car, dt):
        # 이전 충돌로 남은 튕김 속도가 거의 없으면 0으로 정리
        if abs(self.bounce_speed_x) <= 1.0 and abs(self.bounce_speed_y) <= 1.0:
            self.bounce_speed_x = 0.0
            self.bounce_speed_y = 0.0
            return

        next_x = car.x + self.bounce_speed_x * dt
        next_y = car.y + self.bounce_speed_y * dt
        is_hit, _, _ = self.check_wall_hit(next_x, next_y)

        if not is_hit:
            car.x = next_x
            car.y = next_y
        else:
            self.bounce_speed_x = 0.0
            self.bounce_speed_y = 0.0

        # 시간이 지날수록 튕김 속도를 서서히 줄임
        decay = max(0.0, 1.0 - self.bounce_friction * dt)
        self.bounce_speed_x *= decay
        self.bounce_speed_y *= decay

    def apply_wall_bounce(self, car, safe_x, safe_y, bounce_dir_x, bounce_dir_y, dt):
        # 1. 벽에 끼지 않도록 안전 위치에서 트랙 안쪽으로 1.5px 밀어냄
        car.x = safe_x + bounce_dir_x * 1.5
        car.y = safe_y + bounce_dir_y * 1.5

        # 2. 현재 차량의 X, Y 방향 속도 계산
        angle_rad = np.radians(car.angle)
        car_speed_x = car.speed * np.cos(angle_rad)
        car_speed_y = -car.speed * np.sin(angle_rad)

        # 3. 벽 쪽으로 부딪힌 속도 성분으로 튕겨나는 세기 계산
        speed_into_wall = -((car_speed_x * bounce_dir_x) + (car_speed_y * bounce_dir_y))
        current_speed = abs(car.speed)

        impact_speed = max(speed_into_wall, current_speed * 0.35)
        bounce_speed = impact_speed * self.bounce_power

        self.bounce_speed_x = bounce_dir_x * bounce_speed
        self.bounce_speed_y = bounce_dir_y * bounce_speed

        # 4. 벽에 정면으로 박을수록 차량 속도를 크게 줄임 (최소 20% 유지)
        if current_speed > 0:
            head_on_ratio = min(1.0, abs(speed_into_wall) / current_speed)
            car.speed *= max(0.2, 1.0 - 0.8 * head_on_ratio)

        # 5. 충돌 직후 바로 1프레임만큼 튕겨 이동 (이동할 곳이 벽이 아닐 때만)
        bounced_x = car.x + self.bounce_speed_x * dt
        bounced_y = car.y + self.bounce_speed_y * dt
        is_hit_after, _, _ = self.check_wall_hit(bounced_x, bounced_y)
        if not is_hit_after:
            car.x = bounced_x
            car.y = bounced_y

    def handle_collision(self, car, prev_x, prev_y, dt):
        # 1. 이전 충돌로 남아 있는 튕김 이동 먼저 처리
        self.apply_remaining_bounce(car, dt)

        # 2. 빠른 속도로 벽을 뚫고 지나가지 않도록 이동 경로를 3px씩 나눠 검사
        move_x = car.x - prev_x
        move_y = car.y - prev_y
        move_distance = np.hypot(move_x, move_y)
        check_steps = max(1, int(np.ceil(move_distance / 3.0)))

        safe_x, safe_y = prev_x, prev_y
        is_collided = False
        bounce_dir_x, bounce_dir_y = 0.0, 0.0

        for step in range(1, check_steps + 1):
            ratio = step / check_steps
            test_x = prev_x + move_x * ratio
            test_y = prev_y + move_y * ratio

            is_hit, dir_x, dir_y = self.check_wall_hit(test_x, test_y)
            if is_hit:
                is_collided = True
                bounce_dir_x, bounce_dir_y = dir_x, dir_y
                break

            safe_x, safe_y = test_x, test_y

        if not is_collided:
            return

        # 양쪽 벽에 동시에 닿아 방향이 상쇄된 경우, 이동해 온 반대 방향으로 밀어냄
        if bounce_dir_x == 0.0 and bounce_dir_y == 0.0 and move_distance > 0:
            bounce_dir_x = -move_x / move_distance
            bounce_dir_y = -move_y / move_distance

        # 3. 안전 위치로 복귀시키고 튕김·감속 적용
        self.apply_wall_bounce(car, safe_x, safe_y, bounce_dir_x, bounce_dir_y, dt)