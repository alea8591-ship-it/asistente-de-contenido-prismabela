"""Historias = carrusel dorado v5 en formato 9:16 (mismas fotos, mismos textos y letras)."""
from PIL import Image
from mkdorado import fix, B
from mkdorado5 import build, C, S
def crop916(n, x0=None):
    im = Image.open(B + f'dic15/{n}.jpg').convert('RGB'); w = im.height*9//16
    x0 = (im.width - w)//2 if x0 is None else x0
    return fix(im.crop((x0, 0, x0+w, im.height)).resize((1080, 1920), Image.LANCZOS))
stories = [
    ('1758', 0,    [C('ANTES DE QUE', 38, 86), S('el año termine', 104)], 720, 330, 220, [(500, 290, 14), (985, 300, 11)]),
    ('1766', None, [C('GUARDA UN POCO', 38, 86), S('de brillo', 108)], 540, 290, 200, [(190, 290, 13), (890, 330, 11)]),
    ('1797', None, [C('PARA LOS DÍAS', 30, 74), S('sencillos', 88)], 215, 330, 140, [(95, 280, 11), (340, 520, 12)]),
    ('1835', 600,  [C('PARA LOS QUE', 28, 70), S('empiezan', 78, 72), S('de nuevo', 78)], 200, 300, 130, [(80, 260, 11), (335, 560, 10)]),
    ('1709', None, [C('Y PARA TI, QUE LLEGAS', 28, 52), C('AL 2027 CON ALGO', 28, 82), S('hecho a mano', 94)], 735, 330, 220, [(470, 300, 12), (995, 520, 11)]),
]
if __name__ == '__main__':
    for i, (n, x0, *a) in enumerate(stories):
        build(crop916(n, x0), *a).save(f'/home/user/Prismabela_Historia_Dorado_{i+1}.jpg', quality=95)
