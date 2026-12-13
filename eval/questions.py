# -*- coding: utf-8 -*-
"""Conjunto de evaluación: pregunta -> secciones (doc, sección) que la responden.
split='dev' se usa para calibrar el umbral; split='test' solo para reportar resultados."""
Q = [
 # id, split, categoría, pregunta, relevantes
 ("Q01","dev","directa","¿Qué hago si un cliente olvida su contraseña?",[("MAN-001",7),("POL-001",3)]),
 ("Q02","dev","sinónimo","¿Cómo solicito una laptop nueva?",[("PRO-002",2),("PRO-002",3)]),
 ("Q03","dev","sinónimo","Mi cuenta de empleado quedó bloqueada, ¿cómo la desbloqueo?",[("PRO-001",2),("PRO-001",3)]),
 ("Q04","dev","directa","¿A partir de qué monto una transferencia necesita doble autorización?",[("MAN-001",3)]),
 ("Q05","dev","sinónimo","Me equivoqué al capturar un pago ya autorizado, ¿se puede modificar?",[("MAN-001",5)]),
 ("Q06","dev","directa","¿Cuántos días tengo para entregar las facturas de mi viaje?",[("POL-003",4)]),
 ("Q07","dev","ambigua","¿Cuánto tiempo se conservan los expedientes?",[("POL-004",5),("POL-002",5)]),
 ("Q08","dev","sinónimo","¿Qué hago si recibo un correo sospechoso de phishing?",[("PRO-004",2),("POL-001",6)]),
 ("Q09","dev","sinónimo","¿Cada cuánto debo cambiar mi clave de acceso?",[("POL-001",2)]),
 ("Q10","dev","directa","¿Dónde encuentro los manuales vigentes de la empresa?",[("MAN-003",5),("POL-002",4)]),
 ("Q11","test","sinónimo","Un cliente no logra comprobar quién es por el canal habitual, ¿qué procede?",[("MAN-001",8),("POL-001",3)]),
 ("Q12","test","directa","¿Cuántos intentos fallidos bloquean la cuenta del cliente en el portal?",[("MAN-002",5)]),
 ("Q13","test","sinónimo","¿Qué papeles debe entregar un cliente nuevo para darse de alta?",[("POL-004",2)]),
 ("Q14","test","directa","¿A partir de qué monto una operación se considera relevante para reporte?",[("POL-004",4)]),
 ("Q15","test","directa","¿Cuántos días de vacaciones me corresponden?",[("PRO-006",2)]),
 ("Q16","test","directa","¿Con cuánta anticipación debo pedir mis vacaciones?",[("PRO-006",3)]),
 ("Q17","test","ambigua","¿Puedo trabajar desde casa?",[("POL-005",2),("POL-005",3)]),
 ("Q18","test","ambigua","Perdí una memoria USB con información de la empresa, ¿qué hago?",[("POL-001",5),("POL-001",6),("PRO-004",2)]),
 ("Q19","test","directa","¿Cuánto tarda en llegar mi equipo de cómputo una vez aprobado?",[("PRO-002",4)]),
 ("Q20","test","sinónimo","¿Con qué frecuencia se hacen copias de seguridad?",[("PRO-005",2)]),
 ("Q21","test","sinónimo","¿Cómo recupero un archivo que borré por error?",[("PRO-005",4)]),
 ("Q22","test","directa","¿Cuál es el horario de atención a clientes?",[("MAN-002",2)]),
 ("Q23","test","sinónimo","¿En cuánto tiempo se contesta una queja de un cliente?",[("MAN-002",4)]),
 ("Q24","test","complejidad","¿Cómo se cuadran los saldos del banco contra la contabilidad?",[("PRO-003",3),("PRO-003",1)]),
 ("Q25","test","complejidad","¿Qué se hace con las diferencias que siguen sin explicación después de varios días?",[("PRO-003",5)]),
 ("Q26","test","sinónimo","¿Cuánto me reembolsan por el hotel en un viaje de trabajo?",[("POL-003",2)]),
 ("Q27","test","directa","¿Qué cursos debe tomar el personal de nuevo ingreso?",[("MAN-003",3)]),
 ("Q28","test","complejidad","¿Cuánto tiempo se guardan las versiones anteriores de un documento?",[("POL-002",3)]),
 ("Q29","test","complejidad","¿En cuánto tiempo hay que avisar a los clientes si se filtraron sus datos?",[("PRO-004",5)]),
 ("Q30","test","complejidad","¿Qué se hace con un equipo infectado con virus?",[("PRO-004",4)]),
]
# Preguntas sin respuesta documental: el sistema debe indicar que no encontró un resultado confiable.
OOS = [
 ("N01","dev","inexistente","¿Cuál es la receta del pozole?"),
 ("N02","dev","inexistente","¿Quién ganó el partido de fútbol de ayer?"),
 ("N03","dev","inexistente","¿Cómo se configura una impresora 3D?"),
 ("N04","test","inexistente","¿Cuál es el procedimiento para solicitar un crédito hipotecario?"),
 ("N05","test","inexistente","¿Cuál es la política de uso de redes sociales de la empresa?"),
 ("N06","test","inexistente","¿Cuánto gana el director general?"),
]
