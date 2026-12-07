import time
from PIL import Image, ImageDraw, ImageFont
import joystick

CARS = ["Ferrari", "Mclaren", "Porsche", "Genesis"]
MAPS = ["Monza ★", "Monaco ★★", "Suzuka ★★★"]

SCREEN_WIDTH = 240
SCREEN_HEIGHT = 240

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
TITLE_FONT = ImageFont.truetype(FONT_PATH, 20)
TEXT_FONT = ImageFont.truetype(FONT_PATH, 15)


def draw_title_screen():
    screen_image = Image.new("RGB", (SCREEN_WIDTH, SCREEN_HEIGHT), (0, 0, 0))
    draw = ImageDraw.Draw(screen_image)

    draw.text((SCREEN_WIDTH // 2, 80), "F1 racing game", font=TITLE_FONT, fill=(255, 255, 255), anchor="mm")
    draw.text((SCREEN_WIDTH // 2, 160), "press any key", font=TEXT_FONT, fill=(200, 200, 200), anchor="mm")
    return screen_image


def draw_select_screen(header, items, selected_index):
    screen_image = Image.new("RGB", (SCREEN_WIDTH, SCREEN_HEIGHT), (0, 0, 0))
    draw = ImageDraw.Draw(screen_image)

    draw.text((20, 20), header, font=TITLE_FONT, fill=(255, 215, 0))

    start_y = 60
    line_gap = 30
    for index, item_name in enumerate(items):
        if index == selected_index:
            label = f"{item_name} <"
            color = (0, 255, 120)
        else:
            label = item_name
            color = (255, 255, 255)
        draw.text((25, start_y + index * line_gap), label, font=TEXT_FONT, fill=color)

    draw.text(
        (SCREEN_WIDTH // 2, 215),
        "Press A or B button to choose",
        font=TEXT_FONT,
        fill=(180, 180, 180),
        anchor="mm"
    )
    return screen_image


def draw_start_screen(car_name, map_name):
    screen_image = Image.new("RGB", (SCREEN_WIDTH, SCREEN_HEIGHT), (0, 0, 0))
    draw = ImageDraw.Draw(screen_image)

    draw.text((SCREEN_WIDTH // 2, 60), "RACING START!", font=TITLE_FONT, fill=(0, 255, 120), anchor="mm")
    draw.text((SCREEN_WIDTH // 2, 120), f"Car: {car_name}", font=TEXT_FONT, fill=(255, 255, 255), anchor="mm")
    draw.text((SCREEN_WIDTH // 2, 155), f"Map: {map_name}", font=TEXT_FONT, fill=(255, 255, 255), anchor="mm")
    return screen_image


def get_button_states():
    return {
        "UP": not joystick.BUTTON_UP.value,
        "DOWN": not joystick.BUTTON_DOWN.value,
        "LEFT": not joystick.BUTTON_LEFT.value,
        "RIGHT": not joystick.BUTTON_RIGHT.value,
        "CENTER": not joystick.BUTTON_CENTER.value,
        "A": not joystick.BUTTON_A.value,
        "B": not joystick.BUTTON_B.value
    }

def is_just_pressed(current_buttons, prev_buttons, button_name):
    return current_buttons[button_name] and not prev_buttons[button_name]


def wait_any_button():
    prev_buttons = get_button_states()

    while True:
        current_buttons = get_button_states()
        for button_name in current_buttons:
            if is_just_pressed(current_buttons, prev_buttons, button_name):
                return
        prev_buttons = current_buttons
        time.sleep(0.05)

def select_menu_item(disp, header, items):
    selected_index = 0
    disp.image(draw_select_screen(header, items, selected_index))
    prev_buttons = get_button_states()

    while True:
        current_buttons = get_button_states()

        if is_just_pressed(current_buttons, prev_buttons, "UP"):
            selected_index = (selected_index - 1) % len(items)
            disp.image(draw_select_screen(header, items, selected_index))
        elif is_just_pressed(current_buttons, prev_buttons, "DOWN"):
            selected_index = (selected_index + 1) % len(items)
            disp.image(draw_select_screen(header, items, selected_index))
        elif is_just_pressed(current_buttons, prev_buttons, "A") or is_just_pressed(current_buttons, prev_buttons, "B"):
            return items[selected_index]

        prev_buttons = current_buttons
        time.sleep(0.05)

def run_menu(disp):
    disp.image(draw_title_screen())
    wait_any_button()

    selected_car = select_menu_item(disp, "<cars>", CARS)
    selected_map = select_menu_item(disp, "<maps>", MAPS)
    return selected_car, selected_map