"""Contenido del corpus de prueba: documentos internos de una microempresa FICTICIA.

"Distribuciones La Ceiba S.A.S." no existe. Los nombres, NIT, teléfonos y correos son
inventados y sirven solo para evaluar la plataforma (objetivo 5).

Cada documento es una lista de páginas y cada página una lista de bloques:
    ("h", "Título")            -> subtítulo
    ("p", "Texto")             -> párrafo
    ("l", ["ítem", "ítem"])    -> lista con viñetas
    ("t", [[fila], [fila]])    -> tabla (la primera fila es el encabezado)
Cada página del PDF corresponde EXACTAMENTE a una página de esta lista, así el banco de
preguntas puede decir en qué página está cada respuesta.
"""

EMPRESA = "Distribuciones La Ceiba S.A.S."
NIT = "NIT 900.555.123-4"

DOCUMENTOS = [
    # ------------------------------------------------------------------ 1
    {
        "titulo": "Reglamento interno de trabajo",
        "codigo": "RIT-01 · Versión 3 · Enero de 2026",
        "paginas": [
            [
                ("h", "Capítulo I. Generalidades"),
                ("p", f"El presente reglamento interno de trabajo es prescrito por {EMPRESA}, identificada con "
                      f"{NIT}, con domicilio principal en la Calle 36 # 22-15 de Bucaramanga, Santander. "
                      "La empresa se dedica a la distribución de productos de aseo, papelería y cafetería "
                      "para oficinas, colegios y negocios del área metropolitana de Bucaramanga."),
                ("p", "Este reglamento aplica a todos los trabajadores de la empresa, sin importar el tipo de "
                      "contrato, y hace parte de cada contrato de trabajo. Un ejemplar se mantiene publicado "
                      "en la cartelera de la oficina y otro en la bodega."),
                ("h", "Capítulo II. Condiciones de admisión"),
                ("p", "Quien aspire a trabajar en la empresa debe presentar los siguientes documentos:"),
                ("l", ["Hoja de vida actualizada con foto.",
                       "Fotocopia de la cédula de ciudadanía ampliada al 150 %.",
                       "Certificados de los dos últimos empleos y de estudios.",
                       "Certificado de antecedentes disciplinarios de la Procuraduría.",
                       "Examen médico de ingreso, que la empresa ordena y paga.",
                       "Certificado de afiliación a EPS y fondo de pensiones, si ya existe."]),
                ("h", "Periodo de prueba"),
                ("p", "En los contratos a término indefinido el periodo de prueba es de dos (2) meses. En los "
                      "contratos a término fijo inferiores a un año, el periodo de prueba no puede ser superior "
                      "a la quinta parte del término pactado, sin exceder dos meses. El periodo de prueba "
                      "siempre se pacta por escrito. Durante ese tiempo cualquiera de las partes puede terminar "
                      "el contrato sin previo aviso y sin indemnización."),
            ],
            [
                ("h", "Capítulo III. Jornada de trabajo y horarios"),
                ("p", "La jornada ordinaria de la empresa es de cuarenta y dos (42) horas semanales, de acuerdo "
                      "con la reducción gradual de la jornada laboral establecida por la ley. Los horarios son:"),
                ("t", [["Área", "Lunes a viernes", "Sábado"],
                       ["Administrativa", "7:30 a. m. a 12:00 m. y 1:30 p. m. a 5:00 p. m.", "8:00 a. m. a 10:00 a. m."],
                       ["Bodega y despachos", "7:00 a. m. a 3:30 p. m. (30 min de almuerzo)", "7:00 a. m. a 9:00 a. m."],
                       ["Punto de venta", "Turnos rotativos entre 8:00 a. m. y 6:00 p. m.", "Turnos de 8:00 a. m. a 1:00 p. m."]]),
                ("p", "El punto de venta atiende al público de lunes a viernes de 8:00 a. m. a 6:00 p. m. en "
                      "jornada continua y los sábados de 8:00 a. m. a 1:00 p. m. Los domingos y festivos la "
                      "empresa no abre."),
                ("h", "Horas extras"),
                ("p", "Solo se reconocen horas extras cuando la gerente las haya autorizado por escrito antes de "
                      "trabajarlas. La hora extra diurna se paga con un recargo del 25 % y la nocturna con un "
                      "recargo del 75 % sobre el valor de la hora ordinaria. El trabajo excepcional en domingo o "
                      "festivo se paga con el recargo que fije la ley vigente."),
                ("h", "Puntualidad"),
                ("p", "Se concede una tolerancia de diez (10) minutos a la hora de entrada. Tres llegadas tarde "
                      "en un mismo mes calendario generan un llamado de atención escrito que se archiva en la "
                      "hoja de vida del trabajador."),
            ],
            [
                ("h", "Capítulo IV. Vacaciones, permisos y licencias"),
                ("p", "Todo trabajador que haya cumplido un año de servicio tiene derecho a quince (15) días "
                      "hábiles consecutivos de vacaciones remuneradas. Las vacaciones se solicitan con mínimo "
                      "treinta (30) días calendario de anticipación, diligenciando el formato FT-TH-02 "
                      "«Solicitud de vacaciones» y entregándolo a la coordinadora de talento humano. Cada mes "
                      "de enero se publica la programación anual de vacaciones."),
                ("h", "Permisos"),
                ("l", ["Calamidad doméstica comprobada: hasta tres (3) días remunerados.",
                       "Citas médicas: el tiempo necesario, presentando el soporte de la cita.",
                       "Diligencias personales: hasta cuatro (4) horas al mes, que se compensan en la misma semana.",
                       "Votaciones y jurado de votación: según lo dispuesto por la ley electoral."]),
                ("h", "Licencias"),
                ("l", ["Licencia de luto: cinco (5) días hábiles remunerados por fallecimiento del cónyuge, "
                       "compañero permanente o familiar hasta el segundo grado de consanguinidad.",
                       "Licencia de maternidad: dieciocho (18) semanas, según la ley.",
                       "Licencia de paternidad: dos (2) semanas, según la ley.",
                       "Licencia no remunerada: hasta quince (15) días al año, a criterio de la gerencia."]),
                ("h", "Beneficio de cumpleaños"),
                ("p", "Como beneficio propio de la empresa, cada trabajador disfruta de un día libre remunerado "
                      "en la fecha de su cumpleaños. Si el cumpleaños cae en domingo o festivo, el día libre se "
                      "toma el día hábil siguiente."),
            ],
            [
                ("h", "Capítulo V. Obligaciones de los trabajadores"),
                ("l", ["Usar el uniforme de lunes a viernes y portar el carné en un lugar visible.",
                       "Cuidar los equipos, vehículos y mercancías y reportar de inmediato cualquier daño.",
                       "Guardar reserva sobre precios, clientes y demás información confidencial de la empresa.",
                       "Registrar la entrada y la salida en el reloj biométrico.",
                       "Asistir a las capacitaciones programadas por la empresa.",
                       "Usar los elementos de protección personal que la empresa entrega."]),
                ("h", "Capítulo VI. Prohibiciones"),
                ("p", "Además de las prohibiciones del Código Sustantivo del Trabajo, está prohibido:"),
                ("l", ["Presentarse al trabajo bajo los efectos del alcohol o de sustancias psicoactivas.",
                       "Usar el celular personal durante las labores de cargue y descargue de camiones o "
                       "mientras se maneja un vehículo de la empresa.",
                       "Sacar mercancía de la bodega sin la orden de salida firmada.",
                       "Conducir vehículos de la empresa sin licencia de conducción vigente.",
                       "Hacer préstamos de dinero con intereses entre compañeros de trabajo.",
                       "Fumar dentro de la bodega, la oficina o los vehículos.",
                       "Dar a terceros información de clientes o listas de precios sin autorización."]),
            ],
            [
                ("h", "Capítulo VII. Faltas y sanciones disciplinarias"),
                ("p", "Las faltas se clasifican en leves y graves. Las faltas leves se sancionan con llamado de "
                      "atención verbal la primera vez y con llamado de atención escrito en caso de repetirse. "
                      "Las faltas graves se sancionan con suspensión del contrato de hasta ocho (8) días la "
                      "primera vez y de hasta dos (2) meses en caso de reincidencia. Las faltas calificadas "
                      "como justa causa por la ley pueden dar lugar a la terminación del contrato."),
                ("h", "Procedimiento para aplicar sanciones"),
                ("l", ["El trabajador es citado a descargos por escrito con al menos dos (2) días hábiles de anticipación.",
                       "En la diligencia de descargos puede estar acompañado por dos (2) compañeros de trabajo.",
                       "La empresa decide y comunica la decisión por escrito dentro de los cinco (5) días hábiles siguientes.",
                       "El trabajador puede presentar recurso ante la gerencia dentro de los tres (3) días hábiles "
                       "siguientes a la notificación de la sanción."]),
                ("h", "Capítulo VIII. Reclamos"),
                ("p", "Los reclamos de los trabajadores se presentan ante la coordinadora de talento humano, "
                      "Laura Méndez, quien debe dar respuesta en un plazo máximo de diez (10) días hábiles."),
                ("h", "Vigencia"),
                ("p", "Este reglamento rige a partir de su publicación en los lugares de trabajo."),
            ],
        ],
    },
    # ------------------------------------------------------------------ 2
    {
        "titulo": "Manual de procedimientos operativos",
        "codigo": "MPO-01 · Versión 2 · Marzo de 2026",
        "paginas": [
            [
                ("h", "1. Recepción de pedidos"),
                ("p", "Objetivo: registrar cada pedido de forma completa y oportuna. Responsable: asesora comercial."),
                ("p", "Los clientes pueden hacer pedidos por tres canales: el WhatsApp de ventas 300 555 0101, el "
                      "correo pedidos@laceiba-ejemplo.co y de forma presencial en el punto de venta. No se "
                      "reciben pedidos por redes sociales."),
                ("l", ["Paso 1. Verificar que el cliente esté creado en el sistema; si no lo está, crearlo con su RUT.",
                       "Paso 2. Si el pedido es a crédito, consultar el cupo disponible y que el cliente no tenga cartera vencida.",
                       "Paso 3. Registrar el pedido en el sistema en un plazo máximo de dos (2) horas hábiles desde que se recibe.",
                       "Paso 4. Enviar al cliente la confirmación con el número de pedido y la fecha estimada de entrega."]),
                ("p", "Los pedidos recibidos antes de las 11:00 a. m. se despachan el mismo día dentro del área "
                      "metropolitana. Los pedidos recibidos después de esa hora se despachan el siguiente día hábil."),
            ],
            [
                ("h", "2. Alistamiento y despacho"),
                ("p", "Objetivo: entregar el pedido completo y en buen estado. Responsable: jefe de bodega."),
                ("l", ["El alistador separa los productos con la lista de alistamiento (picking) impresa.",
                       "El auxiliar de despacho hace una segunda verificación, producto por producto, antes de empacar.",
                       "Se imprime la remisión en dos copias; el cliente firma una copia que regresa a la oficina."]),
                ("h", "Cobertura y costo de las entregas"),
                ("p", "Las rutas propias de la empresa cubren Bucaramanga, Floridablanca, Girón y Piedecuesta. "
                      "La entrega es gratuita para pedidos iguales o superiores a $300.000; los pedidos de menor "
                      "valor pagan un domicilio de $12.000. Para otros municipios el envío se hace por "
                      "transportadora y el flete corre por cuenta del cliente."),
                ("p", "El tiempo máximo de entrega en el área metropolitana es de dos (2) días hábiles. Si una "
                      "entrega no se puede hacer porque el cliente no está, el conductor deja constancia en la "
                      "remisión y la asesora comercial reprograma la entrega."),
            ],
            [
                ("h", "3. Devoluciones y garantías"),
                ("p", "El cliente tiene cinco (5) días hábiles contados desde la entrega para reportar faltantes, "
                      "productos averiados o errores en el pedido. Después de ese plazo no se aceptan reclamos "
                      "por faltantes."),
                ("l", ["El producto devuelto debe estar sin abrir y en su empaque original.",
                       "La asesora comercial diligencia el formato FT-OP-07 «Devolución de mercancía».",
                       "El jefe de bodega revisa el producto y aprueba o rechaza la devolución.",
                       "Si se aprueba, contabilidad emite la nota crédito en un máximo de tres (3) días hábiles."]),
                ("p", "Los productos de cafetería (alimentos y bebidas) no tienen devolución, salvo que presenten "
                      "un defecto de fábrica o estén vencidos al momento de la entrega."),
                ("p", "Los dispensadores de agua y demás pequeños electrodomésticos tienen una garantía de seis "
                      "(6) meses por defectos de fabricación. La garantía no cubre golpes ni mal uso."),
            ],
            [
                ("h", "4. Manejo de inventario"),
                ("p", "Objetivo: que las existencias del sistema coincidan con las de la bodega. Responsable: jefe de bodega."),
                ("l", ["Conteo cíclico: todos los viernes se cuentan las veinte (20) referencias de mayor rotación.",
                       "Inventario general: dos veces al año, en junio y en diciembre, con la bodega cerrada.",
                       "Si la diferencia entre el conteo y el sistema supera el 2 % del valor, el jefe de bodega "
                       "y la auxiliar contable investigan la causa antes de ajustar.",
                       "El stock mínimo de cada referencia equivale al consumo de dos (2) semanas."]),
                ("p", "La salida de mercancía sigue el método PEPS (primero en entrar, primero en salir), que "
                      "también se usa para valorar el inventario. Los productos vencidos o averiados se separan "
                      "en la zona roja de la bodega, marcada en el piso, hasta que se den de baja."),
                ("p", "La recepción de mercancía de proveedores se hace de lunes a viernes de 7:00 a. m. a 12:00 m., "
                      "contra la orden de compra; lo que no coincide con la orden se rechaza."),
            ],
            [
                ("h", "5. Cierre diario de caja"),
                ("p", "Objetivo: controlar el dinero recibido en el punto de venta. Responsable: cajero(a)."),
                ("l", ["A las 6:15 p. m. el cajero hace el arqueo de caja y diligencia la planilla FT-CO-03.",
                       "La auxiliar contable verifica el arqueo y firma la planilla.",
                       "La base de caja es de $200.000 y siempre debe quedar en la caja fuerte.",
                       "El efectivo que supere $1.000.000 se consigna en el banco al día siguiente antes de las 10:00 a. m."]),
                ("h", "Faltantes y sobrantes"),
                ("p", "Si en el cierre hay un faltante superior a $20.000, el cajero debe reportarlo a la gerente "
                      "ese mismo día por escrito. Los faltantes menores se registran en la planilla. Los "
                      "sobrantes se registran y se consignan; nunca se usan para cubrir faltantes de otros días."),
            ],
        ],
    },
    # ------------------------------------------------------------------ 3
    {
        "titulo": "Política de pagos y cartera",
        "codigo": "PFI-02 · Versión 1 · Febrero de 2026",
        "paginas": [
            [
                ("h", "1. Pagos a proveedores"),
                ("p", "Los pagos a proveedores se programan dos días a la semana: los martes y los jueves. Todos "
                      "los pagos se hacen por transferencia bancaria a la cuenta registrada por el proveedor; no se "
                      "hacen pagos en efectivo ni en cheque."),
                ("p", "El plazo normal de pago es de treinta (30) días calendario contados desde la radicación de "
                      "la factura electrónica. Las facturas radicadas antes del día 25 entran en la programación "
                      "del mes; las radicadas después, en la del mes siguiente."),
                ("p", "Se hace pronto pago cuando el proveedor ofrece un descuento igual o superior al 3 %."),
                ("h", "Aprobación de pagos"),
                ("t", [["Valor del pago", "Quién lo aprueba"],
                       ["Hasta $5.000.000", "Coordinadora administrativa"],
                       ["Más de $5.000.000", "Gerente"],
                       ["Pagos no presupuestados de cualquier valor", "Gerente"]]),
            ],
            [
                ("h", "2. Crédito a clientes"),
                ("p", "Para solicitar crédito, el cliente debe entregar:"),
                ("l", ["RUT actualizado.",
                       "Certificado de existencia y representación legal (Cámara de Comercio) de no más de 30 días.",
                       "Dos (2) referencias comerciales.",
                       "Estados financieros del último año, solo si solicita un cupo mayor a $10.000.000."]),
                ("p", "El cupo inicial máximo para un cliente nuevo es de $3.000.000 y el plazo de crédito es de "
                      "treinta (30) días. El cupo se revisa cada seis meses según el comportamiento de pago."),
                ("h", "3. Gestión de cartera vencida"),
                ("l", ["De 1 a 15 días de vencida: recordatorio por correo y WhatsApp.",
                       "De 16 a 30 días: llamada de la coordinadora administrativa.",
                       "Más de 30 días: se bloquean los nuevos pedidos a crédito hasta que el cliente se ponga al día.",
                       "Más de 90 días: la cartera pasa a cobro prejurídico con el abogado externo."]),
                ("p", "Sobre la cartera vencida se cobran intereses de mora a la tasa máxima legal permitida."),
            ],
            [
                ("h", "4. Caja menor"),
                ("p", "La empresa tiene un fondo de caja menor de $800.000 a cargo de la auxiliar contable. Cada "
                      "gasto por caja menor no puede superar $150.000 por recibo y debe tener factura o "
                      "documento soporte. El reembolso del fondo se solicita cuando se haya gastado el 70 %."),
                ("p", "No se pueden pagar con caja menor salarios, anticipos de nómina ni préstamos a trabajadores."),
                ("h", "5. Gastos de viaje"),
                ("p", "Los viajes de trabajo fuera del área metropolitana deben ser autorizados por la gerente. "
                      "El viático de alimentación es de $45.000 por cada día de viaje. El hospedaje se paga "
                      "directamente al hotel o se reembolsa con factura a nombre de la empresa."),
                ("p", "El trabajador debe legalizar los gastos de viaje dentro de los tres (3) días hábiles "
                      "siguientes a su regreso, entregando las facturas a nombre de Distribuciones La Ceiba S.A.S. "
                      "Los gastos sin soporte se descuentan del anticipo."),
            ],
        ],
    },
    # ------------------------------------------------------------------ 4
    {
        "titulo": "Política de tratamiento de datos personales",
        "codigo": "PDP-01 · Versión 2 · Vigente desde el 1 de febrero de 2025",
        "paginas": [
            [
                ("h", "1. Responsable del tratamiento"),
                ("p", f"{EMPRESA}, {NIT}, Calle 36 # 22-15, Bucaramanga. Teléfono 607 555 0101. Correo para "
                      "asuntos de datos personales: datospersonales@laceiba-ejemplo.co."),
                ("p", "Esta política se expide en cumplimiento de la Ley 1581 de 2012 y del Decreto 1377 de 2013, "
                      "compilado en el Decreto 1074 de 2015."),
                ("h", "2. Finalidades del tratamiento"),
                ("l", ["Clientes: gestionar pedidos, facturación, cobro de cartera y servicio posventa.",
                       "Clientes que lo autoricen: enviar promociones y el catálogo por correo o WhatsApp.",
                       "Proveedores: gestionar compras y pagos.",
                       "Trabajadores y aspirantes: procesos de selección, nómina, seguridad social y SST.",
                       "Visitantes: seguridad de las instalaciones mediante cámaras de videovigilancia."]),
                ("p", "Las grabaciones de las cámaras de videovigilancia se conservan durante treinta (30) días y "
                      "luego se borran automáticamente, salvo que sean necesarias para una investigación."),
            ],
            [
                ("h", "3. Derechos de los titulares"),
                ("p", "Toda persona cuyos datos trate la empresa tiene derecho a:"),
                ("l", ["Conocer, actualizar y rectificar sus datos personales.",
                       "Solicitar prueba de la autorización que otorgó.",
                       "Ser informada sobre el uso que se ha dado a sus datos.",
                       "Presentar quejas ante la Superintendencia de Industria y Comercio (SIC).",
                       "Revocar la autorización y pedir que sus datos se supriman, cuando no exista un deber legal de conservarlos.",
                       "Acceder gratuitamente a sus datos."]),
                ("h", "4. Autorización"),
                ("p", "La autorización se pide por escrito, en el formulario de vinculación de clientes y "
                      "proveedores, o de forma verbal grabada en la línea de ventas. Los datos sensibles, como "
                      "los de salud de los trabajadores, solo se tratan con autorización expresa y nunca es "
                      "obligatorio entregarlos. Los datos de niños, niñas y adolescentes solo se tratan para "
                      "afiliar a los beneficiarios de los trabajadores a la seguridad social."),
            ],
            [
                ("h", "5. Procedimiento para consultas y reclamos"),
                ("p", "Las consultas y reclamos se envían al correo datospersonales@laceiba-ejemplo.co o se "
                      "radican por escrito en la oficina. La persona encargada de atenderlos es la coordinadora "
                      "administrativa, que actúa como oficial de protección de datos."),
                ("l", ["Consultas: se responden en un máximo de diez (10) días hábiles, prorrogables por cinco (5) días hábiles más.",
                       "Reclamos: se responden en un máximo de quince (15) días hábiles, prorrogables por ocho (8) días hábiles más.",
                       "Si el reclamo está incompleto, se pide al interesado completarlo dentro de los cinco (5) días siguientes; "
                       "si pasan dos (2) meses sin respuesta, se entiende que desistió."]),
                ("h", "6. Conservación de la información"),
                ("p", "Los datos se conservan mientras dure la relación con el titular. La información contable y "
                      "tributaria se conserva durante diez (10) años, como lo exige la ley."),
            ],
        ],
    },
    # ------------------------------------------------------------------ 5
    {
        "titulo": "Contrato tipo de suministro",
        "codigo": "CTR-01 · Modelo aprobado por la gerencia · 2026",
        "paginas": [
            [
                ("h", "Contrato de suministro de productos"),
                ("p", f"Entre {EMPRESA}, {NIT}, representada por su gerente, en adelante EL PROVEEDOR, y "
                      "[nombre o razón social del cliente], identificado con [NIT o cédula], en adelante EL "
                      "CLIENTE, se celebra el presente contrato de suministro, que se rige por las siguientes cláusulas."),
                ("h", "Cláusula primera. Objeto"),
                ("p", "EL PROVEEDOR se obliga a suministrar a EL CLIENTE, de forma periódica y según los pedidos "
                      "que este realice, productos de aseo, papelería y cafetería de los incluidos en el catálogo "
                      "vigente de EL PROVEEDOR."),
                ("h", "Cláusula segunda. No exclusividad"),
                ("p", "Este contrato no es exclusivo. EL CLIENTE puede comprar a otros proveedores y EL PROVEEDOR "
                      "puede vender a otros clientes. No existe una cantidad mínima de compra mensual obligatoria."),
            ],
            [
                ("h", "Cláusula tercera. Precio"),
                ("p", "Los precios son los de la lista de precios vigente de EL PROVEEDOR. EL PROVEEDOR puede "
                      "ajustar los precios como máximo una (1) vez por semestre, avisando a EL CLIENTE por escrito "
                      "con treinta (30) días calendario de anticipación."),
                ("h", "Cláusula cuarta. Forma de pago"),
                ("p", "EL PROVEEDOR emitirá factura electrónica por cada entrega. EL CLIENTE pagará cada factura "
                      "dentro de los treinta (30) días calendario siguientes a su recibo. Si EL CLIENTE paga dentro "
                      "de los ocho (8) días siguientes a la factura, recibe un descuento por pronto pago del 2 %. "
                      "En caso de mora, EL CLIENTE pagará intereses a la tasa máxima legal permitida."),
            ],
            [
                ("h", "Cláusula quinta. Pedidos y entregas"),
                ("p", "El valor mínimo de cada pedido es de $150.000 antes de IVA. EL PROVEEDOR entregará los "
                      "pedidos en la dirección registrada por EL CLIENTE dentro de los plazos de su manual de "
                      "procedimientos. EL CLIENTE recibirá la mercancía, revisará las cantidades y firmará la remisión."),
                ("p", "El riesgo de pérdida o daño de la mercancía pasa a EL CLIENTE en el momento en que firma la "
                      "remisión de entrega."),
                ("h", "Cláusula sexta. Obligaciones de las partes"),
                ("p", "EL PROVEEDOR se obliga a: entregar productos en buen estado y dentro de su vida útil; "
                      "entregar las fichas técnicas y hojas de seguridad de los productos químicos; y atender las "
                      "devoluciones según su procedimiento. EL CLIENTE se obliga a: pagar en los plazos pactados, "
                      "informar cualquier cambio de dirección o de persona autorizada para recibir, y almacenar "
                      "los productos químicos según sus hojas de seguridad."),
            ],
            [
                ("h", "Cláusula séptima. Duración"),
                ("p", "El contrato tiene una duración de un (1) año contado desde su firma y se prorroga "
                      "automáticamente por periodos iguales, salvo que alguna de las partes avise por escrito que no "
                      "desea renovarlo con al menos treinta (30) días calendario de anticipación al vencimiento."),
                ("h", "Cláusula octava. Terminación anticipada"),
                ("p", "Cualquiera de las partes puede terminar el contrato por incumplimiento de la otra, dando "
                      "aviso escrito con quince (15) días calendario de anticipación."),
                ("h", "Cláusula novena. Cláusula penal"),
                ("p", "La parte que incumpla pagará a la otra, a título de pena, una suma equivalente al diez por "
                      "ciento (10 %) del valor facturado durante los seis (6) meses anteriores al incumplimiento."),
                ("h", "Cláusula décima. Confidencialidad y controversias"),
                ("p", "Las partes guardarán reserva sobre precios y condiciones durante la vigencia del contrato y "
                      "dos (2) años más. Las diferencias se resolverán primero por arreglo directo en un plazo de "
                      "treinta (30) días y, si no hay acuerdo, mediante conciliación en el centro de conciliación "
                      "de la Cámara de Comercio de Bucaramanga."),
            ],
        ],
    },
    # ------------------------------------------------------------------ 6
    {
        "titulo": "Catálogo de productos y precios 2026",
        "codigo": "CAT-2026-2 · Segundo semestre de 2026",
        "paginas": [
            [
                ("h", "Línea de aseo"),
                ("t", [["Código", "Producto", "Presentación", "Precio"],
                       ["AS-001", "Detergente en polvo", "Bolsa 3 kg", "$28.900"],
                       ["AS-002", "Jabón líquido para manos", "Galón 3.785 ml", "$24.500"],
                       ["AS-003", "Hipoclorito de sodio 5,25 %", "Galón 3.785 ml", "$9.800"],
                       ["AS-004", "Desinfectante multiusos aroma lavanda", "Galón 3.785 ml", "$15.200"],
                       ["AS-005", "Papel higiénico institucional", "Paca 4 rollos x 250 m", "$46.000"],
                       ["AS-006", "Toalla de manos en Z", "Caja 24 paquetes", "$72.000"],
                       ["AS-007", "Bolsa de basura negra 90 x 110 cm", "Paquete x 10", "$8.500"],
                       ["AS-008", "Guantes de nitrilo talla M", "Caja x 100", "$21.000"],
                       ["AS-009", "Trapero de algodón", "Unidad", "$11.500"],
                       ["AS-010", "Escoba de cerda suave", "Unidad", "$9.900"]]),
            ],
            [
                ("h", "Línea de papelería"),
                ("t", [["Código", "Producto", "Presentación", "Precio"],
                       ["PA-001", "Papel bond tamaño carta 75 g", "Resma 500 hojas", "$19.800"],
                       ["PA-002", "Papel bond tamaño oficio 75 g", "Resma 500 hojas", "$23.500"],
                       ["PA-003", "Esfero tinta negra", "Caja x 12", "$14.400"],
                       ["PA-004", "Marcador borrable para tablero", "Caja x 4 colores", "$12.900"],
                       ["PA-005", "Cuaderno argollado 100 hojas", "Unidad", "$9.600"],
                       ["PA-006", "Carpeta AZ tamaño oficio", "Unidad", "$11.200"],
                       ["PA-007", "Grapadora estándar", "Unidad", "$18.700"],
                       ["PA-008", "Ganchos para grapadora 26/6", "Caja x 5.000", "$4.300"],
                       ["PA-009", "Tóner compatible HP 85A", "Unidad", "$65.000"],
                       ["PA-010", "Sobre de manila tamaño carta", "Paquete x 50", "$16.000"]]),
            ],
            [
                ("h", "Línea de cafetería"),
                ("t", [["Código", "Producto", "Presentación", "Precio"],
                       ["CF-001", "Café molido tostión media", "Bolsa 500 g", "$17.500"],
                       ["CF-002", "Azúcar en sobres", "Caja x 200 sobres", "$13.800"],
                       ["CF-003", "Vaso biodegradable 7 oz", "Paquete x 50", "$6.900"],
                       ["CF-004", "Mezcladores de madera", "Paquete x 1.000", "$5.200"],
                       ["CF-005", "Agua en botellón", "Botellón 20 L", "$12.000"],
                       ["CF-006", "Aromática surtida", "Caja x 20 sobres", "$4.800"],
                       ["CF-007", "Crema no láctea", "Frasco 400 g", "$14.600"],
                       ["CF-008", "Galletas surtidas", "Paquete x 24", "$15.900"],
                       ["CF-009", "Dispensador de agua frío y caliente", "Unidad", "$389.000"]]),
                ("p", "El botellón de agua (CF-005) es retornable. La primera compra incluye un depósito de $25.000 "
                      "por el envase, que se devuelve cuando el cliente entrega el envase vacío."),
            ],
            [
                ("h", "Condiciones comerciales"),
                ("l", ["Vigencia: precios válidos del 1 de julio al 31 de diciembre de 2026 o hasta agotar existencias.",
                       "Todos los precios de este catálogo están expresados antes de IVA; se les suma el IVA del 19 %.",
                       "Pedido mínimo: $150.000 antes de IVA.",
                       "Descuento por volumen: 5 % en pedidos superiores a $1.000.000 y 8 % en pedidos superiores "
                       "a $3.000.000. El descuento por volumen no es acumulable con el descuento por pronto pago.",
                       "Medios de pago: transferencia, PSE, datáfono y efectivo en el punto de venta. El pago "
                       "contraentrega solo aplica en el área metropolitana de Bucaramanga."]),
                ("p", "Para cotizaciones especiales o productos que no aparecen en el catálogo, comuníquese con la "
                      "asesora comercial al WhatsApp 300 555 0101."),
            ],
        ],
    },
    # ------------------------------------------------------------------ 7
    {
        "titulo": "Manual del sistema de seguridad y salud en el trabajo",
        "codigo": "SST-01 · Versión 4 · Enero de 2026",
        "paginas": [
            [
                ("h", "1. Política y responsables"),
                ("p", f"{EMPRESA} se compromete a proteger la seguridad y la salud de todos sus trabajadores, "
                      "contratistas y visitantes, a identificar los peligros y controlar los riesgos, y a cumplir la "
                      "normatividad vigente en seguridad y salud en el trabajo (SST)."),
                ("p", "El responsable del Sistema de Gestión de SST (SG-SST) es Andrés Rueda, tecnólogo en "
                      "seguridad y salud en el trabajo con licencia vigente y curso de 50 horas. Por tener menos de "
                      "diez trabajadores, la empresa cuenta con un vigía de SST en lugar de un COPASST. El vigía se "
                      "elige por votación de los trabajadores cada dos (2) años."),
                ("p", "La empresa aplica los estándares mínimos de la Resolución 0312 de 2019 para empresas de "
                      "menos de diez trabajadores y hace la autoevaluación del SG-SST cada año en diciembre."),
            ],
            [
                ("h", "2. Elementos de protección personal (EPP)"),
                ("t", [["Actividad", "EPP obligatorio"],
                       ["Cargue, descargue y bodega", "Botas de seguridad con puntera y guantes de carnaza"],
                       ["Manipulación de químicos (hipoclorito, desinfectantes)", "Guantes de nitrilo, gafas de seguridad y tapabocas"],
                       ["Conducción de vehículos", "Cinturón de seguridad y chaleco reflectivo"]]),
                ("p", "Las botas de seguridad se reponen cada seis (6) meses o antes si se deterioran. Los guantes se "
                      "reponen cuando se rompen. Toda entrega de EPP queda registrada en el formato FT-SST-04."),
                ("h", "3. Levantamiento manual de cargas"),
                ("p", "El peso máximo que un trabajador puede levantar solo es de 25 kg para hombres y 12,5 kg para "
                      "mujeres. Las cargas más pesadas se mueven entre dos personas o con la carretilla. Se debe "
                      "doblar las rodillas y mantener la espalda recta."),
            ],
            [
                ("h", "4. Plan de emergencias"),
                ("p", "La brigada de emergencias tiene tres (3) integrantes entrenados en primeros auxilios, "
                      "evacuación y uso de extintores."),
                ("l", ["Extintores multipropósito ABC de 10 libras en la bodega, la oficina y el punto de venta. "
                       "Se recargan cada año en el mes de marzo.",
                       "Botiquín de primeros auxilios en la recepción, revisado cada mes por el vigía de SST.",
                       "Punto de encuentro: andén frente a la sede, en la esquina de la Calle 36 con Carrera 23.",
                       "La empresa participa cada año en el Simulacro Nacional de Respuesta a Emergencias, en octubre."]),
                ("p", "En caso de evacuación, salga sin correr por la ruta señalizada, no use el ascensor de carga y "
                      "repórtese con el líder de la brigada en el punto de encuentro."),
            ],
            [
                ("h", "5. Reporte e investigación de accidentes"),
                ("l", ["El trabajador accidentado o un compañero avisa de inmediato al jefe inmediato.",
                       "La empresa reporta el accidente a la ARL en el formato FURAT dentro de los dos (2) días "
                       "hábiles siguientes a su ocurrencia.",
                       "El accidente se investiga dentro de los quince (15) días calendario siguientes, con la "
                       "participación del jefe inmediato, el vigía y el responsable del SG-SST.",
                       "Los incidentes (eventos sin lesión) también se reportan en el formato FT-SST-09."]),
                ("h", "6. Exámenes médicos ocupacionales"),
                ("p", "La empresa ordena y paga exámenes médicos ocupacionales de ingreso, periódicos (una vez al "
                      "año) y de retiro. Los resultados los conserva la IPS; la empresa solo recibe el concepto de aptitud."),
            ],
        ],
    },
]
