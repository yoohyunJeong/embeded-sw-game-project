from PIL import Image
from engine import CarState

CAR_SPECS = {
    "Ferrari": {
        "max_speed": 255.0,
        "base_accel": 120.0,
        "boost_max_speed": 380.0,
        "boost_accel_multiplier": 2.0,
    },
    "Mclaren": {
        "max_speed": 245.0,
        "base_accel": 125.0,
        "boost_max_speed": 400.0,
        "boost_accel_multiplier": 2.3,
    },
    "Porsche": {
        "max_speed": 235.0,
        "base_accel": 145.0,
        "boost_max_speed": 355.0,
        "boost_accel_multiplier": 2.1,
    },
    "Genesis": {
        "max_speed": 240.0,
        "base_accel": 130.0,
        "boost_max_speed": 365.0,
        "boost_accel_multiplier": 1.9,
    }
}

def create_car(  # 맵마다 시작 좌표 다름, 게임 시작 시 이를 지정해 줌
    start_x: float = 0.0,
    start_y: float = 0.0,
    start_angle: float = 0.0,
    start_speed: float = 0.0,
    car_name: str = "Ferrari"
):
    specs = CAR_SPECS.get(car_name, CAR_SPECS["Ferrari"])
    return CarState(
        x=start_x,
        y=start_y,
        angle=start_angle,
        speed=start_speed,
        max_speed=specs["max_speed"],
        base_accel=specs["base_accel"],
        boost_max_speed=specs["boost_max_speed"],
        boost_accel_multiplier=specs["boost_accel_multiplier"]
    )

def load_car_image(image_path):
    return Image.open(image_path).convert("RGBA")

def draw_car(frame, car_image, car, view_box):
    rotated_image = car_image.rotate(car.angle, expand=True)

    camera_left, camera_top, camera_right, camera_bottom = view_box
    car_width, car_height = rotated_image.size

    draw_x = round(car.x - camera_left) - (car_width // 2)
    draw_y = round(car.y - camera_top) - (car_height // 2)

    frame.paste(rotated_image, (draw_x, draw_y), rotated_image)