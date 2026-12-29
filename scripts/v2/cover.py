"""Cover image for the Vision Board 2027 reel: full board + title."""
from PIL import Image, ImageDraw
import board
from lib import W, CREAM, M8, SC
board.BY0, board.BY1 = 545, 1665
base = board.board_base()
for (tp, sp, cx, cy, rot, fix) in board.build_items():
    board.place(base, sp, cx, cy + 275, rot, fix)
board.lights(base, 1.3, 1.0)
base.alpha_composite(board.flame(0.4), (205-65, 1510-105))
d = ImageDraw.Draw(base)
d.text((W/2, 345), '5 TIPS PARA CREAR TU', font=M8(60), fill=(255, 255, 255), anchor='mm')
d.text((W/2, 455), 'vision board', font=SC(140), fill=CREAM, anchor='mm')
base.convert('RGB').save('/home/user/Prismabela_Vision_Board_portada.jpg', quality=95)
