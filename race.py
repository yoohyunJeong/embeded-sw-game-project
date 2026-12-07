import time
import numpy as np
from PIL import Image, ImageDraw
from engine import CarState


class RaceManager:
    def __init__(
        self,
        track_img: Image.Image,
        start_angle: float = 0.0,
        target_laps: int = 1,
    ):
        rgb = np.asarray(track_img.convert("RGB"), dtype=np.uint8)
        self.map_h, self.map_w = rgb.shape[:2]

        red_mask = (rgb[:, :, 0] >= 200) & (rgb[:, :, 1] <= 80) & (rgb[:, :, 2] <= 80)
        ys, xs = np.where(red_mask)

        if len(xs) == 0:
            raise ValueError("맵 이미지에서 빨간색 출발선을 찾을 수 없습니다.")

        self.finish_mask = red_mask
        self.start_x = float(xs.mean())
        self.start_y = float(ys.mean())
        self.start_angle = float(start_angle)

        rad = np.radians(self.start_angle)
        self.forward_x = float(np.cos(rad))
        self.forward_y = float(-np.sin(rad))

        bg_color = rgb[0, 0].astype(np.int16)
        small_rgb = rgb[::8, ::8].astype(np.int16)
        track_mask = np.abs(small_rgb - bg_color).sum(axis=2) > 40
        ty, tx = np.where(track_mask)

        if len(tx) > 0:
            dists = np.hypot(tx * 8.0 - self.start_x, ty * 8.0 - self.start_y)
            self.checkpoint_dist = float(dists.max()) * 0.65
        else:
            self.checkpoint_dist = max(self.map_w, self.map_h) * 0.35

        self.target_laps = int(target_laps)
        self.reset()

    def reset(self) -> None:
        self.laps = 0
        self.passed_checkpoint = False
        self.on_finish_line = True
        self.finished = False
        self.start_time = time.perf_counter()
        self.elapsed_time = 0.0

    def _touches_finish_line(
        self,
        prev_x: float,
        prev_y: float,
        cur_x: float,
        cur_y: float,
    ) -> bool:
        dx = cur_x - prev_x
        dy = cur_y - prev_y
        dist = float(np.hypot(dx, dy))
        steps = max(1, int(np.ceil(dist)))

        for i in range(steps + 1):
            t = i / steps
            ix = int(round(prev_x + dx * t))
            iy = int(round(prev_y + dy * t))
            if 0 <= ix < self.map_w and 0 <= iy < self.map_h:
                if self.finish_mask[iy, ix]:
                    return True
        return False

    def update(self, car: CarState, prev_x: float, prev_y: float) -> bool:
        if self.finished:
            return True

        self.elapsed_time = time.perf_counter() - self.start_time

        dist_from_start = float(np.hypot(car.x - self.start_x, car.y - self.start_y))
        if not self.passed_checkpoint and dist_from_start >= self.checkpoint_dist:
            self.passed_checkpoint = True

        touching = self._touches_finish_line(prev_x, prev_y, car.x, car.y)

        if touching and not self.on_finish_line and self.passed_checkpoint:
            move_dot = (car.x - prev_x) * self.forward_x + (car.y - prev_y) * self.forward_y
            if move_dot > 0:
                self.laps += 1
                self.passed_checkpoint = False
                if self.laps >= self.target_laps:
                    self.finished = True

        self.on_finish_line = touching
        return self.finished


def draw_finish_overlay(frame: Image.Image, elapsed_time: float) -> Image.Image:
    draw = ImageDraw.Draw(frame)
    draw.rectangle([30, 85, 210, 155], fill=(0, 0, 0), outline=(255, 255, 255), width=2)
    draw.text((88, 100), "FINISH!", fill=(255, 220, 0))
    draw.text((64, 125), f"TIME: {elapsed_time:.2f}s", fill=(255, 255, 255))
    return frame