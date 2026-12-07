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
        self.bounce_power = bounce_power
        self.bounce_friction = bounce_friction

        self.edge_check_points = []
        for degree in range(0, 360, 30):
            angle_rad = np.radians(degree)
            offset_x = np.cos(angle_rad) * car_radius
            offset_y = np.sin(angle_rad) * car_radius
            self.edge_check_points.append((offset_x, offset_y))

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

        for offset_x, offset_y in self.edge_check_points:
            if self.is_wall_pixel(car_x + offset_x, car_y + offset_y):
                hit_count += 1
                push_x -= offset_x
                push_y -= offset_y

        if hit_count == 0 and not self.is_wall_pixel(car_x, car_y):
            return False, 0.0, 0.0
        length = np.hypot(push_x, push_y)
        if length > 0:
            return True, push_x / length, push_y / length

        return True, 0.0, 0.0

    def apply_remaining_bounce(self, car, dt):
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

        decay = max(0.0, 1.0 - self.bounce_friction * dt)
        self.bounce_speed_x *= decay
        self.bounce_speed_y *= decay

    def apply_wall_bounce(self, car, safe_x, safe_y, bounce_dir_x, bounce_dir_y, dt):
        car.x = safe_x + bounce_dir_x * 1.5
        car.y = safe_y + bounce_dir_y * 1.5

        angle_rad = np.radians(car.angle)
        car_speed_x = car.speed * np.cos(angle_rad)
        car_speed_y = -car.speed * np.sin(angle_rad)

        speed_into_wall = -((car_speed_x * bounce_dir_x) + (car_speed_y * bounce_dir_y))
        current_speed = abs(car.speed)

        impact_speed = max(speed_into_wall, current_speed * 0.35)
        bounce_speed = impact_speed * self.bounce_power

        self.bounce_speed_x = bounce_dir_x * bounce_speed
        self.bounce_speed_y = bounce_dir_y * bounce_speed

        if current_speed > 0:
            head_on_ratio = min(1.0, abs(speed_into_wall) / current_speed)
            car.speed *= max(0.2, 1.0 - 0.8 * head_on_ratio)

        bounced_x = car.x + self.bounce_speed_x * dt
        bounced_y = car.y + self.bounce_speed_y * dt
        is_hit_after, _, _ = self.check_wall_hit(bounced_x, bounced_y)
        if not is_hit_after:
            car.x = bounced_x
            car.y = bounced_y

    def handle_collision(self, car, prev_x, prev_y, dt):
        self.apply_remaining_bounce(car, dt)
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

        if bounce_dir_x == 0.0 and bounce_dir_y == 0.0 and move_distance > 0:
            bounce_dir_x = -move_x / move_distance
            bounce_dir_y = -move_y / move_distance

        self.apply_wall_bounce(car, safe_x, safe_y, bounce_dir_x, bounce_dir_y, dt)