import os
from PIL import Image
import numpy as np

ROAD = 0
WALL = 1
BACKGROUND = 2
FINISH = 3

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
MAP_IMAGE_DIR = os.path.join(PROJECT_DIR, "images", "map_images")

MAP_FILES = {
    "Monza ★": "Monza.png",
    "Monaco ★★": "Monaco.png",
    "Suzuka ★★★": "Suzuka.png",
}


def load_map(map_name):
    map_path = os.path.join(MAP_IMAGE_DIR, MAP_FILES[map_name])

    track_image = Image.open(map_path).convert("RGB")
    track_pixels = np.asarray(track_image)

    red = track_pixels[:, :, 0]
    green = track_pixels[:, :, 1]
    blue = track_pixels[:, :, 2]

    max_color = track_pixels.max(axis=2)
    min_color = track_pixels.min(axis=2)

    is_road_pixel = (min_color >= 80) & (max_color <= 179) & ((max_color - min_color) <= 30)
    is_wall_pixel = (red >= 180) & (green >= 180) & (blue >= 180)
    is_finish_pixel = (red >= 135) & (green <= 115) & (blue <= 115)

    collision_map = np.full(red.shape, BACKGROUND, dtype=np.int8)
    collision_map[is_road_pixel] = ROAD
    collision_map[is_wall_pixel] = WALL
    collision_map[is_finish_pixel] = FINISH

    return track_image, collision_map