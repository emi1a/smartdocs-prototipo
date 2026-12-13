# -*- coding: utf-8 -*-
"""Contenido simulado de la base documental de FinanData Corporation.
Todos los documentos son ficticios (no contienen información real)."""

DOCS = [
    # ------------------------------------------------------------------ MAN-001 v3.2
    dict(
        doc_id="MAN-001", archivo="MAN-001_Manual_Operaciones_Financieras_v3.2.docx", fmt="docx",
        titulo="Manual de Operaciones Financieras", tipo="Manual", departamento="Operaciones Administrativas",
        version="3.2", fecha="2026-03-15", estado="vigente", tema="Operaciones financieras", repositorio="SharePoint",
        secciones=[
            ("Objetivo y alcance",
             "Este manual establece las reglas para registrar, autorizar y conciliar las operaciones financieras de FinanData Corporation. "
             "Aplica a todo el personal de Operaciones Administrativas y a los analistas que atienden a clientes del Portal de Clientes."),
            ("Registro de operaciones",
             "Toda operación se captura en el sistema contable el mismo día hábil en que se recibe. El capturista verifica el monto, la divisa y la cuenta "
             "destino contra el comprobante original antes de guardar el registro. Las operaciones capturadas sin comprobante se marcan como pendientes y no pueden autorizarse."),
            ("Transferencias interbancarias",
             "Las transferencias interbancarias mayores a 250,000 MXN requieren doble autorización: primero el supervisor de la mesa de operaciones y después el gerente del área. "
             "Las transferencias se ejecutan antes de las 15:00 horas para que se acrediten el mismo día hábil; las solicitadas después de esa hora se programan para el siguiente día."),
            ("Cierre diario",
             "Al terminar la jornada el analista concilia los saldos del sistema contable contra los reportes bancarios y genera el reporte de cierre. "
             "Cualquier diferencia se registra en la bitácora de excepciones con su monto y su posible causa, y se informa al supervisor antes de las 18:30 horas."),
            ("Corrección de errores de captura",
             "Cuando se detecta un error después de que la operación fue autorizada, el registro original no se edita ni se elimina. "
             "El analista genera una operación de reverso con su propio folio y una justificación escrita, y posteriormente captura la operación correcta. "
             "El supervisor revisa que el reverso y la nueva operación cuadren con el comprobante."),
            ("Devoluciones a clientes",
             "Las devoluciones se aprueban por el supervisor dentro de los 5 días hábiles posteriores a la solicitud del cliente. "
             "El reembolso se realiza siempre a la misma cuenta de origen del pago y nunca en efectivo."),
            ("Soporte a clientes del Portal: restablecimiento de contraseña",
             "Cuando un cliente informa que olvidó su contraseña del Portal de Clientes, el analista primero valida su identidad conforme a la sección de verificación de identidad "
             "de la Política de Seguridad de la Información. Una vez validada la identidad, genera un enlace de restablecimiento desde la consola del Portal y lo envía al correo electrónico registrado del cliente. "
             "El enlace caduca a los 30 minutos y solo puede usarse una vez. Bajo ninguna circunstancia se comunica una clave por teléfono ni por mensaje de texto. "
             "Al concluir, el analista registra el caso en la bitácora de atención."),
            ("Escalamiento de casos especiales",
             "Si el cliente no puede validar su identidad por el canal habitual, por ejemplo porque cambió de número telefónico o de correo, el analista no restablece el acceso. "
             "El caso se escala al área de Cumplimiento, que solicita identificación oficial vigente y comprobante de domicilio y resuelve el caso en un máximo de 2 días hábiles."),
        ],
    ),
    # ------------------------------------------------------------------ MAN-001 v3.1 (no vigente)
    dict(
        doc_id="MAN-001", archivo="MAN-001_Manual_Operaciones_Financieras_v3.1.docx", fmt="docx",
        titulo="Manual de Operaciones Financieras", tipo="Manual", departamento="Operaciones Administrativas",
        version="3.1", fecha="2025-09-01", estado="no vigente", tema="Operaciones financieras", repositorio="SharePoint",
        secciones=[
            ("Objetivo y alcance",
             "Este manual establece las reglas para registrar, autorizar y conciliar las operaciones financieras de FinanData Corporation."),
            ("Registro de operaciones",
             "Toda operación se captura en el sistema contable dentro de las 48 horas posteriores a su recepción. El capturista verifica el monto y la cuenta destino."),
            ("Transferencias interbancarias",
             "Las transferencias interbancarias mayores a 100,000 MXN requieren la autorización del supervisor de la mesa de operaciones. "
             "Las transferencias se ejecutan antes de las 14:00 horas para que se acrediten el mismo día hábil."),
            ("Cierre diario",
             "Al terminar la jornada el analista concilia los saldos y genera el reporte de cierre, que entrega al supervisor al día siguiente."),
            ("Corrección de errores de captura",
             "Cuando se detecta un error de captura, el analista edita directamente el registro y deja una nota en el campo de comentarios."),
            ("Devoluciones a clientes",
             "Las devoluciones se aprueban por el supervisor dentro de los 10 días hábiles posteriores a la solicitud del cliente."),
            ("Soporte a clientes del Portal: restablecimiento de contraseña",
             "Cuando un cliente olvida su contraseña, el analista le asigna una contraseña temporal y se la comunica por teléfono después de preguntarle su fecha de nacimiento. "
             "El cliente debe cambiarla en su siguiente inicio de sesión."),
        ],
    ),
    # ------------------------------------------------------------------ POL-001
    dict(
        doc_id="POL-001", archivo="POL-001_Politica_Seguridad_Informacion_v2.0.docx", fmt="docx",
        titulo="Política de Seguridad de la Información", tipo="Política", departamento="Tecnologías de la Información",
        version="2.0", fecha="2026-01-20", estado="vigente", tema="Autenticación y accesos", repositorio="Unidad de red compartida",
        secciones=[
            ("Propósito y alcance",
             "Esta política define los controles mínimos para proteger la información de FinanData Corporation y de sus clientes. "
             "Es de observancia obligatoria para todo el personal, practicantes y proveedores con acceso a los sistemas de la empresa."),
            ("Requisitos de contraseñas",
             "Las contraseñas de los sistemas internos deben tener un mínimo de 12 caracteres e incluir mayúsculas, minúsculas, números y símbolos. "
             "Deben cambiarse cada 90 días y no se puede reutilizar ninguna de las últimas 5 contraseñas. Está prohibido compartir las contraseñas o anotarlas en lugares visibles."),
            ("Verificación de identidad del cliente",
             "Antes de modificar las credenciales o los datos de acceso de un cliente, el analista debe confirmar su identidad con al menos dos factores independientes: "
             "un dato que solo el cliente conoce, como los últimos cuatro dígitos de su contrato o su RFC, y un código de un solo uso enviado al teléfono o al correo registrados. "
             "Si alguno de los factores falla, el analista no debe continuar con el trámite."),
            ("Clasificación de la información",
             "La información se clasifica en cuatro niveles: Pública, Interna, Confidencial y Restringida. Los datos personales y financieros de los clientes son Confidenciales como mínimo. "
             "Toda persona que genere un documento es responsable de asignarle su nivel de clasificación."),
            ("Uso de dispositivos y medios extraíbles",
             "Está prohibido conectar memorias USB, discos externos u otros medios extraíbles a los equipos de la empresa sin autorización escrita de Tecnologías de la Información. "
             "La pérdida o robo de cualquier dispositivo o medio que contenga información de la empresa debe reportarse de inmediato."),
            ("Reporte de incidentes de seguridad",
             "Cualquier sospecha de acceso no autorizado, correo sospechoso, pérdida de equipo o fuga de información debe reportarse a Tecnologías de la Información en un máximo de 1 hora desde que se detecta. "
             "No se deben abrir archivos adjuntos ni enlaces de correos de remitentes desconocidos."),
            ("Autenticación multifactor",
             "El acceso a los sistemas financieros, a la red privada virtual (VPN) y al correo corporativo desde fuera de las oficinas requiere autenticación multifactor. "
             "Los códigos de verificación son personales e intransferibles."),
        ],
    ),
    # ------------------------------------------------------------------ PRO-001
    dict(
        doc_id="PRO-001", archivo="PRO-001_Procedimiento_Recuperacion_Credenciales_v1.4.pdf", fmt="pdf",
        titulo="Procedimiento de Recuperación de Credenciales de Colaboradores", tipo="Procedimiento", departamento="Tecnologías de la Información",
        version="1.4", fecha="2026-02-10", estado="vigente", tema="Autenticación y accesos", repositorio="SharePoint",
        secciones=[
            ("Objetivo",
             "Establecer los pasos para restablecer el acceso de un colaborador a los sistemas internos cuando no puede iniciar sesión."),
            ("Cuándo aplica",
             "Este procedimiento aplica cuando la cuenta del colaborador quedó bloqueada después de 5 intentos fallidos de inicio de sesión, cuando las credenciales caducaron "
             "o cuando el colaborador no recuerda su clave de acceso. No aplica a los clientes del Portal de Clientes."),
            ("Pasos para restablecer el acceso",
             "Paso 1. El colaborador abre un ticket en la Mesa de Servicio, por el portal interno o al teléfono 5500. "
             "Paso 2. El técnico valida la identidad con el número de empleado y el nombre del jefe inmediato. "
             "Paso 3. El técnico genera una clave temporal y la entrega en persona o por el canal de mensajería corporativo. "
             "Paso 4. En el primer inicio de sesión el sistema obliga al colaborador a definir una clave nueva. "
             "Paso 5. El técnico cierra el ticket y registra la fecha y hora de la atención."),
            ("Tiempos de atención",
             "Los tickets de restablecimiento de acceso son de prioridad alta y se atienden en un máximo de 30 minutos en horario laboral. "
             "Fuera de horario se atienden a primera hora del siguiente día hábil."),
            ("Cuentas inactivas",
             "Las cuentas sin actividad durante 60 días se desactivan automáticamente. Para reactivarlas, el jefe inmediato debe solicitarlo por ticket y justificar el motivo."),
        ],
    ),
    # ------------------------------------------------------------------ PRO-002
    dict(
        doc_id="PRO-002", archivo="PRO-002_Procedimiento_Solicitud_Equipo_Computo_v2.1.pdf", fmt="pdf",
        titulo="Procedimiento de Solicitud de Equipo de Cómputo", tipo="Procedimiento", departamento="Tecnologías de la Información",
        version="2.1", fecha="2026-04-05", estado="vigente", tema="Recursos tecnológicos", repositorio="SharePoint",
        secciones=[
            ("Objetivo",
             "Definir cómo se solicita, autoriza y entrega el equipo de cómputo (computadoras portátiles, de escritorio y accesorios) para el personal de FinanData Corporation."),
            ("Solicitud del equipo",
             "El jefe del área llena el formato FT-TI-05 en el portal de la Mesa de Servicio e indica el nombre del colaborador, el puesto, el tipo de equipo y la justificación. "
             "No se atienden solicitudes enviadas por correo o de manera verbal."),
            ("Autorización",
             "El gerente del área aprueba la solicitud dentro de 2 días hábiles. Si el costo del equipo supera los 30,000 MXN, también debe aprobarla el departamento de Finanzas. "
             "Las solicitudes sin autorización completa se devuelven al solicitante."),
            ("Entrega del equipo",
             "Tecnologías de la Información entrega el equipo configurado en un máximo de 10 días hábiles después de la autorización final. "
             "El colaborador firma la carta responsiva en el momento de la entrega."),
            ("Reemplazo por daño, robo o pérdida",
             "En caso de daño, robo o pérdida el colaborador debe levantar un reporte en la Mesa de Servicio el mismo día y entregar el acta correspondiente. "
             "El reemplazo se tramita con el mismo formato FT-TI-05 y se evalúa si procede algún cargo al colaborador."),
            ("Devolución del equipo",
             "Al terminar la relación laboral o cambiar de puesto, el colaborador devuelve el equipo y sus accesorios a Tecnologías de la Información, que respalda y borra la información antes de reasignarlo."),
        ],
    ),
    # ------------------------------------------------------------------ PRO-003
    dict(
        doc_id="PRO-003", archivo="PRO-003_Procedimiento_Conciliacion_Bancaria_v1.2.pdf", fmt="pdf",
        titulo="Procedimiento de Conciliación Bancaria", tipo="Procedimiento", departamento="Operaciones Administrativas",
        version="1.2", fecha="2025-11-12", estado="vigente", tema="Operaciones financieras", repositorio="Unidad de red compartida",
        secciones=[
            ("Objetivo",
             "Asegurar que los saldos registrados en la contabilidad de FinanData Corporation coincidan con los saldos reportados por los bancos."),
            ("Insumos necesarios",
             "Para conciliar se requieren el estado de cuenta bancario del periodo, el auxiliar contable de la cuenta y el reporte de operaciones pendientes del cierre anterior."),
            ("Pasos de la conciliación",
             "Paso 1. Comparar cada movimiento del estado de cuenta contra el auxiliar contable. "
             "Paso 2. Marcar los movimientos que aparecen en ambos registros con el mismo importe y fecha. "
             "Paso 3. Listar los movimientos que solo aparecen en uno de los dos registros. "
             "Paso 4. Calcular el saldo conciliado y verificar que la diferencia sea cero. "
             "Paso 5. Firmar el formato de conciliación y enviarlo al supervisor."),
            ("Partidas en tránsito",
             "Los cheques emitidos y los depósitos que aún no se reflejan en el banco se consideran partidas en tránsito. "
             "Se documentan en el formato de conciliación y se revisan nuevamente en el siguiente cierre."),
            ("Diferencias no identificadas",
             "Si después de la conciliación quedan diferencias sin explicación por más de 3 días hábiles, el analista las escala al contador general con la evidencia de los movimientos revisados. "
             "Mientras tanto, la diferencia se registra en la cuenta de partidas por aclarar."),
        ],
    ),
    # ------------------------------------------------------------------ POL-002
    dict(
        doc_id="POL-002", archivo="POL-002_Politica_Gestion_Documental_v1.5.docx", fmt="docx",
        titulo="Política de Gestión Documental y Control de Versiones", tipo="Política", departamento="Gestión Documental",
        version="1.5", fecha="2025-10-30", estado="vigente", tema="Gestión documental", repositorio="Unidad de red compartida",
        secciones=[
            ("Propósito",
             "Esta política establece cómo se crean, almacenan, actualizan y conservan los documentos normativos de FinanData Corporation."),
            ("Nomenclatura de documentos",
             "Cada documento lleva un código con el tipo, un consecutivo y la versión, por ejemplo MAN-001 versión 3.2. "
             "Los tipos son MAN para manuales, POL para políticas y PRO para procedimientos."),
            ("Control de versiones",
             "Solo puede existir una versión vigente de cada documento. Cuando se publica una versión nueva, la anterior se marca como no vigente y se conserva en el archivo por 5 años. "
             "Las versiones no vigentes no deben utilizarse para ejecutar procesos."),
            ("Repositorios autorizados",
             "Los documentos oficiales solo pueden almacenarse en SharePoint o en la unidad de red compartida del área. "
             "Está prohibido guardar copias oficiales en equipos personales, correos o servicios de almacenamiento externos."),
            ("Retención y archivo",
             "Los expedientes financieros y de clientes se conservan 10 años. Los documentos administrativos de uso interno se conservan 5 años. "
             "Al vencer el plazo, Gestión Documental propone la baja y el área responsable la autoriza."),
            ("Aprobación de documentos",
             "Todo documento nuevo o modificado es revisado por el área de Cumplimiento y aprobado por la gerencia responsable antes de publicarse. "
             "Gestión Documental registra la fecha de aprobación y actualiza el índice de documentos."),
        ],
    ),
    # ------------------------------------------------------------------ POL-003
    dict(
        doc_id="POL-003", archivo="POL-003_Politica_Gastos_Viaticos_v1.1.docx", fmt="docx",
        titulo="Política de Gastos y Viáticos", tipo="Política", departamento="Recursos Humanos",
        version="1.1", fecha="2026-02-01", estado="vigente", tema="Gastos y viáticos", repositorio="SharePoint",
        secciones=[
            ("Propósito",
             "Regular los gastos de viaje del personal que viaja por motivos de trabajo, para que sean razonables, comprobables y estén autorizados."),
            ("Límites de hospedaje",
             "El hospedaje en ciudades nacionales tiene un límite de 1,800 MXN por noche, y en el extranjero de 150 USD por noche. "
             "Los gastos que excedan el límite requieren la autorización previa del gerente del área."),
            ("Alimentos y transporte",
             "Los alimentos tienen un límite de 450 MXN por día en viajes nacionales. El transporte terrestre debe realizarse preferentemente en taxi autorizado o transporte por aplicación; "
             "los vuelos se compran con al menos 7 días de anticipación."),
            ("Comprobación de gastos",
             "El colaborador tiene 5 días hábiles después de su regreso para comprobar sus gastos con facturas (CFDI) en el sistema de gastos. "
             "Los gastos sin factura no se reembolsan y el colaborador debe devolver los anticipos no comprobados."),
            ("Anticipos de viaje",
             "Los anticipos se solicitan con al menos 5 días de anticipación y se depositan en la cuenta de nómina del colaborador."),
        ],
    ),
    # ------------------------------------------------------------------ MAN-002
    dict(
        doc_id="MAN-002", archivo="MAN-002_Manual_Atencion_Clientes_Portal_v2.4.docx", fmt="docx",
        titulo="Manual de Atención a Clientes del Portal", tipo="Manual", departamento="Operaciones Administrativas",
        version="2.4", fecha="2026-05-18", estado="vigente", tema="Atención a clientes", repositorio="SharePoint",
        secciones=[
            ("Objetivo",
             "Guiar al personal de atención en la comunicación con los clientes del Portal de Clientes de FinanData Corporation, para brindar un servicio uniforme, claro y seguro."),
            ("Horarios de atención",
             "La atención a clientes opera de lunes a viernes de 8:00 a 18:00 horas y los sábados de 9:00 a 13:00 horas. "
             "Los domingos y días festivos solo está disponible el autoservicio del Portal."),
            ("Tiempos de respuesta",
             "Las llamadas se atienden de inmediato; los correos electrónicos se responden en un máximo de 24 horas hábiles y los mensajes del chat en menos de 5 minutos. "
             "Si el caso requiere más tiempo, se informa al cliente y se le da un folio de seguimiento."),
            ("Quejas y aclaraciones",
             "Toda queja se registra con un folio y se turna al área responsable. La respuesta formal al cliente debe entregarse en un máximo de 10 días hábiles. "
             "Las quejas relacionadas con cargos no reconocidos se atienden con prioridad."),
            ("Bloqueo de la cuenta del cliente",
             "El Portal bloquea la cuenta del cliente después de 3 intentos fallidos consecutivos de inicio de sesión. "
             "El desbloqueo lo realiza el analista únicamente después de verificar la identidad del cliente con dos factores."),
            ("Comunicación con el cliente",
             "El personal debe usar un lenguaje claro y cordial. Nunca se solicita al cliente su NIP, su contraseña completa ni los códigos de verificación que recibe. "
             "Ante cualquier duda sobre la identidad del interlocutor, se suspende la atención y se pide al cliente que se comunique por el canal oficial."),
        ],
    ),
    # ------------------------------------------------------------------ POL-004
    dict(
        doc_id="POL-004", archivo="POL-004_Politica_PLD_Conocimiento_Cliente_v3.0.docx", fmt="docx",
        titulo="Política de Prevención de Lavado de Dinero y Conocimiento del Cliente", tipo="Política", departamento="Cumplimiento",
        version="3.0", fecha="2026-03-02", estado="vigente", tema="Cumplimiento normativo", repositorio="Unidad de red compartida",
        secciones=[
            ("Propósito",
             "Establecer los criterios para conocer a los clientes de FinanData Corporation y detectar operaciones que puedan estar relacionadas con lavado de dinero."),
            ("Identificación de clientes",
             "Para abrir un expediente, el cliente persona física debe presentar una identificación oficial vigente, comprobante de domicilio con antigüedad no mayor a 3 meses y su clave del RFC. "
             "Las personas morales presentan además su acta constitutiva y el poder del representante legal."),
            ("Operaciones inusuales",
             "Se consideran inusuales las operaciones que no concuerdan con el perfil del cliente o que se fraccionan para evitar los umbrales de reporte. "
             "El personal que las detecte debe informarlo a Cumplimiento el mismo día, sin avisar al cliente."),
            ("Operaciones relevantes",
             "Se consideran operaciones relevantes las que igualan o superan 7,500 USD o su equivalente en moneda nacional. "
             "Cumplimiento las reporta a la autoridad dentro de los plazos establecidos."),
            ("Conservación de expedientes",
             "Los expedientes de identificación de clientes y los registros de sus operaciones se conservan por un mínimo de 10 años contados a partir de la terminación de la relación comercial."),
        ],
    ),
    # ------------------------------------------------------------------ PRO-004
    dict(
        doc_id="PRO-004", archivo="PRO-004_Procedimiento_Gestion_Incidentes_Seguridad_v1.3.pdf", fmt="pdf",
        titulo="Procedimiento de Gestión de Incidentes de Seguridad", tipo="Procedimiento", departamento="Tecnologías de la Información",
        version="1.3", fecha="2026-01-27", estado="vigente", tema="Seguridad de la información", repositorio="SharePoint",
        secciones=[
            ("Objetivo",
             "Definir cómo se detectan, contienen y resuelven los incidentes que afectan la seguridad de la información de FinanData Corporation."),
            ("Detección y reporte",
             "Cualquier colaborador que reciba un correo de phishing, note un comportamiento extraño en su equipo o sospeche de un acceso no autorizado debe reportarlo a la Mesa de Servicio, "
             "adjuntando una captura del correo o del mensaje de error. No se debe reenviar el correo sospechoso a otras personas."),
            ("Clasificación de severidad",
             "El equipo de seguridad clasifica el incidente como bajo, medio, alto o crítico según la cantidad de usuarios afectados y la sensibilidad de la información comprometida. "
             "Los incidentes críticos se informan a la dirección en menos de 2 horas."),
            ("Contención",
             "Para contener un incidente el técnico desconecta de la red el equipo infectado o comprometido, sin apagarlo, para preservar la evidencia. "
             "Además bloquea las cuentas involucradas y restablece sus credenciales."),
            ("Notificación a clientes afectados",
             "Si un incidente expuso datos de clientes, Cumplimiento y el área jurídica notifican a los clientes afectados y a la autoridad en un máximo de 72 horas desde la confirmación del incidente."),
            ("Lecciones aprendidas",
             "Dentro de los 10 días hábiles posteriores al cierre del incidente se elabora un informe con la causa raíz, las acciones realizadas y las mejoras propuestas."),
        ],
    ),
    # ------------------------------------------------------------------ MAN-003
    dict(
        doc_id="MAN-003", archivo="MAN-003_Manual_Incorporacion_Personal_Nuevo_v1.0.docx", fmt="docx",
        titulo="Manual de Incorporación de Personal Nuevo", tipo="Manual", departamento="Recursos Humanos",
        version="1.0", fecha="2026-06-01", estado="vigente", tema="Capacitación e incorporación", repositorio="SharePoint",
        secciones=[
            ("Objetivo",
             "Facilitar la integración del personal de nuevo ingreso para que conozca la empresa, sus sistemas y su normatividad desde la primera semana."),
            ("Primer día",
             "El primer día el colaborador recibe su gafete, su equipo de cómputo y sus accesos a los sistemas. Recursos Humanos le presenta a su jefe inmediato y al mentor asignado."),
            ("Capacitación obligatoria",
             "Durante la primera semana el colaborador debe completar los cursos en línea de Seguridad de la Información, Prevención de Lavado de Dinero y Código de Ética. "
             "El acceso a los sistemas financieros se habilita una vez aprobados los tres cursos."),
            ("Mentor asignado",
             "Cada colaborador nuevo tiene un mentor, que es un compañero con más de un año de antigüedad, quien resuelve dudas operativas durante los primeros 3 meses."),
            ("Dónde consultar la normatividad",
             "Los manuales, políticas y procedimientos vigentes están disponibles en el repositorio SharePoint de la empresa, organizados por departamento. "
             "Si no se encuentra un documento, se solicita a Gestión Documental."),
        ],
    ),
    # ------------------------------------------------------------------ PRO-005
    dict(
        doc_id="PRO-005", archivo="PRO-005_Procedimiento_Respaldo_Recuperacion_v1.1.pdf", fmt="pdf",
        titulo="Procedimiento de Respaldo y Recuperación de Información", tipo="Procedimiento", departamento="Tecnologías de la Información",
        version="1.1", fecha="2025-12-09", estado="vigente", tema="Seguridad de la información", repositorio="Unidad de red compartida",
        secciones=[
            ("Objetivo",
             "Garantizar que la información crítica de FinanData Corporation pueda recuperarse ante una falla, un borrado accidental o un incidente de seguridad."),
            ("Frecuencia de los respaldos",
             "Se realiza un respaldo incremental todos los días a las 23:00 horas y un respaldo completo cada domingo. Los respaldos se almacenan en un sitio externo cifrado."),
            ("Retención de los respaldos",
             "Los respaldos diarios se conservan 30 días y los respaldos completos semanales se conservan 12 meses."),
            ("Restauración de archivos",
             "Para recuperar un archivo borrado o dañado, el colaborador abre un ticket en la Mesa de Servicio indicando la ruta del archivo y la fecha aproximada. "
             "La restauración requiere la autorización del responsable de la información y se completa en un máximo de 1 día hábil."),
            ("Pruebas de restauración",
             "Cada trimestre Tecnologías de la Información realiza una prueba de restauración con una muestra de los respaldos y documenta el resultado."),
        ],
    ),
    # ------------------------------------------------------------------ POL-005
    dict(
        doc_id="POL-005", archivo="POL-005_Politica_Trabajo_Remoto_v1.2.docx", fmt="docx",
        titulo="Política de Trabajo Remoto", tipo="Política", departamento="Recursos Humanos",
        version="1.2", fecha="2026-04-22", estado="vigente", tema="Condiciones laborales", repositorio="SharePoint",
        secciones=[
            ("Propósito",
             "Establecer las condiciones bajo las cuales el personal de FinanData Corporation puede realizar sus actividades de manera remota."),
            ("Elegibilidad",
             "El personal con más de 6 meses de antigüedad y con funciones que no requieren presencia física puede trabajar desde su domicilio hasta 3 días por semana, previa autorización de su jefe inmediato."),
            ("Equipo y conexión",
             "El trabajo remoto se realiza únicamente con el equipo de cómputo proporcionado por la empresa y conectado a la red privada virtual (VPN). "
             "No se permite acceder a los sistemas financieros desde equipos personales."),
            ("Confidencialidad en trabajo remoto",
             "El colaborador no debe trabajar con información confidencial en cafeterías ni en redes de Wi-Fi públicas, y debe bloquear su pantalla al ausentarse."),
            ("Horario y disponibilidad",
             "El horario de trabajo remoto es el mismo que el presencial y el colaborador debe estar disponible en los canales corporativos durante toda la jornada."),
        ],
    ),
    # ------------------------------------------------------------------ PRO-006
    dict(
        doc_id="PRO-006", archivo="PRO-006_Procedimiento_Vacaciones_Permisos_v2.0.pdf", fmt="pdf",
        titulo="Procedimiento de Solicitud de Vacaciones y Permisos", tipo="Procedimiento", departamento="Recursos Humanos",
        version="2.0", fecha="2026-01-12", estado="vigente", tema="Condiciones laborales", repositorio="SharePoint",
        secciones=[
            ("Objetivo",
             "Explicar cómo el personal solicita sus días de vacaciones y permisos y cómo se autorizan."),
            ("Días de vacaciones",
             "Los días de vacaciones dependen de la antigüedad: 12 días en el primer año, 14 días en el segundo, 16 días en el tercero y 18 días en el cuarto año. "
             "A partir del quinto año se agregan 2 días cada cinco años."),
            ("Solicitud de vacaciones",
             "El colaborador registra su solicitud en el sistema de Recursos Humanos con al menos 15 días naturales de anticipación. "
             "El jefe inmediato la aprueba o rechaza en un máximo de 3 días hábiles, cuidando que el área mantenga cobertura."),
            ("Permisos por emergencia familiar",
             "Por fallecimiento de un familiar directo se otorgan 3 días con goce de sueldo. El colaborador avisa a su jefe inmediato el mismo día y presenta el comprobante en un máximo de 5 días hábiles."),
            ("Incapacidades médicas",
             "Las incapacidades se presentan a Recursos Humanos en un máximo de 3 días hábiles después de su expedición, con el certificado oficial."),
        ],
    ),
]
