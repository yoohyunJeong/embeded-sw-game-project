import board
from digitalio import DigitalInOut, Direction

BUTTON_A=DigitalInOut(board.D5)
BUTTON_A.direction=Direction.INPUT
BUTTON_B=DigitalInOut(board.D6)
BUTTON_B.direction=Direction.INPUT
BUTTON_LEFT=DigitalInOut(board.D27)
BUTTON_LEFT.direction=Direction.INPUT
BUTTON_RIGHT=DigitalInOut(board.D23)
BUTTON_RIGHT.direction=Direction.INPUT
BUTTON_UP=DigitalInOut(board.D17)
BUTTON_UP.direction=Direction.INPUT
BUTTON_DOWN=DigitalInOut(board.D22)
BUTTON_DOWN.direction=Direction.INPUT
BUTTON_CENTER=DigitalInOut(board.D4)
BUTTON_CENTER.direction=Direction.INPUT