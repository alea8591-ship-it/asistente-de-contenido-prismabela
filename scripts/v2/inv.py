from lib import *
import lib
lib.SKIP.add(1)
lib.FIX.update({('2077',9.22):14.74,('2074',2.74):7.05})
seq=clip('iv',[
('2069',21.70,23.94,'Hoy tengo dos invitados especiales.'),
('2069',25.94,27.26,'Abril, ¿qué quieres decir?'),
('2069',27.54,29.42,'¡Bienvenidos todos a Prismabela!'),
('2071',4.26,12.0,'Y Max, ¿qué opina? ¡Guau! ¡Guau! ¡Guau!'),
('2074',2.74,6.98,'Isa, te quiero hacer unas preguntas sobre Prismabela.'),
('2075',4.24,6.66,'¿Cuáles son tus accesorios favoritos?'),
('2075',12.12,15.74,'Abril, a mí me encantan las pulseras. Estos sets los amo.'),
('2075',20.80,24.32,'Yo tengo una rosada y una morada que me dio mi mamá.'),
('2076',0.00,2.34,'Isa, ¿te gusta grabar conmigo?'),
('2076',12.70,16.52,'Abril, me encanta grabar contigo. Eres una princesa muy hermosa.'),
('2070',0.76,6.92,'Que vengan a Prismabela porque hay collares, pulseras, aretes muy bonitos que a mí me encantan.'),
('2077',9.22,14.68,'Yo quiero que vengan y compren muchos accesorios en Prismabela.')])
seq.append(card('iv_end','Prismabela','Hecho con el alma',total=3.0,type_dur=1.3,seed=7))
final(seq,'invitados_v2.mp4'); print('ok')
