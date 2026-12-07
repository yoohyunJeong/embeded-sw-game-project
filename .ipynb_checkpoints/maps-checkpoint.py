import gc
import os
from PIL import Image
import numpy as np

ROAD = 0
WALL = 1
BACKGROUND = 2
FINISH = 3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAP_DIR = os.path.join(BASE_DIR, "images", "map_images")

MAP_FILES = {
    "Monza ★": "Monza.png",
    "Monaco ★★": "Monaco.png",
    "Suzuka ★★★": "Suzuka.png",
}


def load_map(map_name: str):
    if map_name not in MAP_FILES:
        raise ValueError(f"등록되지 않은 맵입니다: {map_name}")

    map_path = os.path.join(MAP_DIR, MAP_FILES[map_name])
    if not os.path.exists(map_path):
        raise FileNotFoundError(f"맵 파일을 찾을 수 없습니다: {map_path}")

    track_img = Image.open(map_path).convert("RGB")
    rgb = np.asarray(track_img, dtype=np.uint8)
    r = rgb[:, :, 0]
    g = rgb[:, :, 1]
    b = rgb[:, :, 2]

    c_max = np.maximum(np.maximum(r, g), b)
    c_min = np.minimum(np.minimum(r, g), b)

    is_road = (c_min >= 80) & (c_max <= 179) & ((c_max - c_min) <= 30)
    is_wall = (r >= 180) & (g >= 180) & (b >= 180)
    is_finish = (r >= 135) & (g <= 115) & (b <= 115)

    collision_map = np.full(r.shape, BACKGROUND, dtype=np.int8)
    collision_map[is_road] = ROAD
    collision_map[is_wall] = WALL
    collision_map[is_finish] = FINISH

    del rgb, r, g, b, c_max, c_min, is_road, is_wall, is_finish
    gc.collect()

    return track_img, collision_map