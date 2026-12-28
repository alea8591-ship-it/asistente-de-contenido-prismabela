from lib import *
import lib
lib.SKIP.add(1)
lib.ZOOM=',scale=1458:2592:flags=lanczos,crop=1080:1920:189:150'
lib.FIX.update({('2043',4.08):7.08,('2044',41.15):43.16,('2037',0.72):3.28})
seq=[]
seq.append(card('h0',None,'Si pudieras resumir tu 2026 en una sola palabra, ¿cuál sería?',total=4.6,type_dur=2.8,seed=1))
seq+=clip('y1',[('2031',12.98,13.92,'Crecimiento.'),('2031',23.18,24.94,'Porque fue un año de aprendizaje,'),('2031',26.74,28.18,'retos y oportunidades.')])
seq.append(card('h2','Pregunta 2','¿Qué es lo que más te enorgullece del 2026?',seed=2))
seq+=clip('y2',[('2036',10.42,12.95,'Ver cómo un sueño llamado Prismabela sigue creciendo'),('2036',14.78,16.12,'y llegando a más hogares.')])
seq.append(card('h3','Pregunta 3','¿Qué decides dejar atrás este año?',seed=3))
seq+=clip('y3',[('2037',0.72,3.02,'Los miedos, las inseguridades'),('2039',10.08,11.95,'y todas esas veces que dudé'),('2039',13.52,14.88,'de lo que era capaz de lograr.')])
seq.append(card('h4','Pregunta 4','¿Cuál es tu mayor propósito para el 2027?',seed=4))
seq+=clip('y4',[('2040',8.32,10.02,'Seguir creciendo como mujer'),('2040',11.72,12.88,'y emprendedora,'),('2040',15.28,17.42,'sin olvidarme de disfrutar el camino.')])
seq.append(card('h5','Para cerrar','La última luz del 2026',total=3.4,type_dur=1.6,seed=5))
seq+=clip('y5',[('2043',4.08,6.22,'Hoy encendemos la última luz del 2026,'),('2043',10.38,12.52,'agradeciendo por todo lo vivido'),('2043',16.08,18.85,'y recibiendo con ilusión todo lo que está por venir.'),
('2044',0.88,2.92,'Gracias por creer en Prismabela,'),('2044',7.66,10.35,'por acompañarnos y hacer parte de este sueño.'),
('2044',13.85,16.85,'Que el 2027 nos encuentre soñando más grande,'),('2044',18.95,20.45,'viviendo con propósito'),('2044',22.38,24.55,'y disfrutando las pequeñas cosas.'),
('2044',26.58,28.20,'Que nunca nos falten los sueños'),('2044',35.88,38.72,'por cumplir y motivos para encender una luz.'),
('2044',41.15,42.35,'¡Feliz 2027!'),('2044',46.35,48.05,'Con amor, Prismabela.')])
final(seq,'resumen2026_v4.mp4'); print('ok')
