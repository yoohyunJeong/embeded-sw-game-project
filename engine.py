from dataclasses import dataclass
from enum import IntEnum
import numpy as np


class Direction(IntEnum):
    NONE = -1
    RIGHT = 0
    UP = 90
    LEFT = 180
    DOWN = 270


@dataclass
class CarState:
    x: float = 0.0
    y: float = 0.0
    angle: float = 0.0
    speed: float = 0.0
    target_direction: Direction = Direction.NONE
    is_braking: bool = False
    is_boosting: bool = False
    turn_speed: float = 150.0
    turn_deceleration: float = 40.0
    base_accel: float = 120.0
    brake_deceleration: float = 240.0
    max_speed: float = 240.0
    boost_max_speed: float = 360.0
    boost_accel_multiplier: float = 2.0
    boost_duration: float = 2.0
    boost_cooldown: float = 5.0
    boost_timer: float = 0.0
    boost_cooldown_timer: float = 0.0
    boost_active: bool = False


def update_boost(car, delta_time):
    if car.boost_active:
        car.boost_timer -= delta_time
        if car.boost_timer <= 0.0:
            car.boost_timer = 0.0
            car.boost_active = False
            car.boost_cooldown_timer = car.boost_cooldown
    elif car.boost_cooldown_timer > 0.0:
        car.boost_cooldown_timer = max(0.0, car.boost_cooldown_timer - delta_time)

    can_start_boost = (
        car.is_boosting
        and not car.is_braking
        and not car.boost_active
        and car.boost_cooldown_timer == 0.0
    )
    if can_start_boost:
        car.boost_active = True
        car.boost_timer = car.boost_duration


def update_speed(car, delta_time):
    if car.is_braking:
        car.speed = max(0.0, car.speed - car.brake_deceleration * delta_time)
    elif car.boost_active:
        boost_accel = car.base_accel * car.boost_accel_multiplier
        car.speed = min(car.boost_max_speed, car.speed + boost_accel * delta_time)
    elif car.speed > car.max_speed:
        car.speed = max(car.max_speed, car.speed - car.base_accel * delta_time)
    else:
        car.speed = min(car.max_speed, car.speed + car.base_accel * delta_time)


def update_angle(car, delta_time):
    if car.target_direction == Direction.NONE or car.speed <= 1.0:
        return

    target_angle = car.target_direction.value
    left_angle_diff = (target_angle - car.angle) % 360.0
    right_angle_diff = 360.0 - left_angle_diff
    min_angle_diff = min(left_angle_diff, right_angle_diff)

    if min_angle_diff == 0.0:
        return

    speed_ratio = car.speed / car.max_speed
    turn_ratio = max(0.15, 1.2 - 0.8 * speed_ratio)
    max_turn_angle = car.turn_speed * turn_ratio * delta_time

    if min_angle_diff <= max_turn_angle:
        car.angle = target_angle
    elif left_angle_diff <= right_angle_diff:
        car.angle = (car.angle + max_turn_angle) % 360.0
    else:
        car.angle = (car.angle - max_turn_angle) % 360.0

    car.speed = max(0.0, car.speed - car.turn_deceleration * delta_time)


def update_position(car, delta_time):
    move_distance = car.speed * delta_time
    angle_rad = np.radians(car.angle)
    car.x += move_distance * np.cos(angle_rad)
    car.y -= move_distance * np.sin(angle_rad)


def update_car(car, delta_time):
    update_boost(car, delta_time)
    update_speed(car, delta_time)
    update_angle(car, delta_time)
    update_position(car, delta_time)