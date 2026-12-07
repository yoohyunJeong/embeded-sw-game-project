import numpy as np
from PIL import Image

VIEW_WIDTH = 240
VIEW_HEIGHT = 240

def calculate_view_box(
    car_x: float,
    car_y: float,
    angle_degree: float,
    map_width: int,
    map_height: int,
    offset: float = 80.0
):
    camera_center_x = car_x + offset * float(np.cos(np.radians(angle_degree)))
    camera_center_y = car_y + offset * float(-np.sin(np.radians(angle_degree)))

    camera_view_box_start_vertex_x = int(round(camera_center_x - VIEW_WIDTH / 2))
    camera_view_box_start_vertex_y = int(round(camera_center_y - VIEW_HEIGHT / 2))

    max_camera_view_box_start_vertex_x = max(0, map_width - VIEW_WIDTH)
    max_camera_view_box_start_vertex_y = max(0, map_height - VIEW_HEIGHT)

    camera_view_box_start_vertex_x = max(0, min(camera_view_box_start_vertex_x, max_camera_view_box_start_vertex_x))
    camera_view_box_start_vertex_y = max(0, min(camera_view_box_start_vertex_y, max_camera_view_box_start_vertex_y))

    return (
        camera_view_box_start_vertex_x,
        camera_view_box_start_vertex_y,
        camera_view_box_start_vertex_x + VIEW_WIDTH,
        camera_view_box_start_vertex_y + VIEW_HEIGHT
    )

def crop_view(track_img: Image.Image, box: tuple[int, int, int, int]):
    return track_img.crop(box)