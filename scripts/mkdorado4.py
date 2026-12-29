"""Carrusel dorado v4: estilo v3 con textos opción B (una sola frase repartida en las 5 fotos)."""
from mkdorado import crop45
from mkdorado2 import CG, CGI, WINE
from mkdorado3 import build, f, K
L = lambda *ts, s=84, g=80: [(t, f(CGI, s), WINE, g) for t in ts[:-1]] + [(ts[-1], f(CGI, s), WINE, 0)]
slides = [
    ('1758', L('Antes de que', 'el año termine', s=96, g=92), 745, 150, 230, [(530, 105, 15), (985, 100, 11), (975, 330, 13)]),
    ('1766', L('guarda un poco', 'de brillo', s=88, g=84), 540, 125, 200, [(170, 110, 13), (915, 170, 11)]),
    ('1797', L('para los días', 'sencillos', s=74, g=74), 200, 250, 140, [(95, 160, 11), (320, 410, 12)]),
    ('1835', L('para los que', 'empiezan', 'de nuevo', s=66, g=66), 200, 170, 130, [(80, 95, 11), (330, 380, 10)]),
    ('1709', L('y para ti, que llegas', 'al 2027 con algo', 'hecho a mano', s=72, g=74), 735, 130, 220, [(470, 90, 12), (995, 300, 11)]),
]
if __name__ == '__main__':
    for i, (n, *a) in enumerate(slides):
        build(crop45(n), *a).save(f'/home/user/Prismabela_Carrusel_Dorado_v4_{i+1}.jpg', quality=95)
