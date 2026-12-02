# BOLETA Estudio Interactivo — aprobado 21/10/2026
Extiende specs/catalogo-telegram. Sustituye reglas históricas incompatibles (PIN público, abono 50% fijo, tasa ficticia, colores anteriores). Diseño C con bloque guía A, fotos reales actuales y nueva mascota solo con un tattoo debajo de ojo izquierdo. Se conserva FastAPI y frontend ligero: prompt React era referencia de animaciones, no orden de migrar.

RF-20: El sistema deberá ofrecer tema claro/oscuro, conservar elección y respetar reduced-motion.
RF-21: CUANDO el cliente pida ayuda, el guía ofrecerá tutorial contextual de explorar, elegir variante, selección y consulta WhatsApp. Consulta no confirma pago/reserva.
RF-22 (actualizado por usuario 22/10): La intro mostrará contador 1→100 al menos un segundo en cada carga (objetivo 1,2 s + cierre breve), identificado como presentación y no como progreso real de descarga. Respetará reduced-motion y tendrá retirada CSS si falla JS. Ninguna descarga Spotify/video en carga inicial.
RF-23 (sustituido por usuario 22/10): Retirar completamente ruleta y premios de storefront y editor. Endpoint anterior devuelve 410 sin adjudicar ni modificar históricos. Configuración publicada no incluye campaña; se aceptan versiones antiguas sin reactivarla.
RF-24: El formulario sin registro recogerá nombre y WhatsApp con consentimiento promocional separado no preseleccionado. Rechazo no impedirá comprar ni usar guía. Leads privados/export admin, baja por WhatsApp y sin PII analítica.
RF-25: El editor autenticado permitirá editar fuentes permitidas, frases, colores, fotos, secciones, FAQ, playlist y contactos con borrador/preview/publicación/reversión persistente.
RF-26: El backend rechazará bypass de sesión, persistirá galerías/tallas/settings completos y no informará éxito de escrituras remotas fallidas.
RF-27: La radio cargará iframe oficial Spotify únicamente tras clic; estado UI no fingirá reproducción real.
RF-28: El encargo generará WhatsApp con códigos, productos, variantes, cantidades, precio confirmado/pendiente, fecha estimada, tasa fechada cuando exista y condiciones aprobadas; nunca aplicará abono no configurado.
RF-29: Estadísticas privadas contarán eventos agregados; clic WhatsApp se distingue de conversación y pago. Promociones solo contactos con consentimiento.
RF-30: Digital Solution tendrá sección/contacto B2B independiente (repo verificado), sin promesas de resultados inventadas.
RF-31: El catálogo debe ser usable a 360/390/430px, teclado/foco/alt, targets >=44px, sin overflow; imágenes responsivas y módulos progresivos.
RF-32: El diseño original del guía debe preservarse; solo se añade un tattoo pequeño bajo su ojo izquierdo.

RF-33: Guía de cuerpo completo sin recorte en popup móvil; logo Digital Solution proporcionado y editable; sin planeta hero. Tres bocetos móviles basados en videos proporcionados para escoger próxima dirección visual, manteniendo catálogo y encargo prioritarios.

RF-34 (aprobado22/10): Implementar Vitrina Cromada: hero con marco/luces y productos originales como cutouts; catálogo inmediatamente debajo con fotos QC intactas. Todas las piezas disponibles por carga progresiva. Editor conserva fondo y fuente hero editables. Desplegar sobre servicio existente; autenticación administrativa desde secreto Render mínimo10caracteres según solicitud expresa, sin literal en repo.

RF-35 (aprobado30/11/2026): Mercancía recibida; venta con pago completo, sin preventa ni fecha de llegada. Carrito exige entrega personal en Barquisimeto, delivery en Barquisimeto (zona) o envío nacional (ciudad/estado). Datos de destino solo en memoria y WhatsApp, nunca analítica/localStorage. Costo y plazo de traslado se confirman aparte. Preservar agotados, archivos, variantes y precios; referencia BCV ceil(USD+4) por unidad. Mensaje no acredita pago.


RF-36 (aprobado01/12/2026): Referencia BCV por unidad=ceil(USD+5), expresada en dólares enteros. Sustituye el margen anterior de $4. Precio USD base, pago completo y entrega se conservan.


RF-37 (aprobado02/12/2026): Métricas propias con aceptación/rechazo visibles y revocación desde Privacidad. Visitas por carga, estimación de navegadores por mes, tiempo activo visible con pausa tras60s inactivo, origen acotado, dispositivo, productos y pasos hasta WhatsApp. Sin URLs completas, búsquedas, PII ni IDs crudos persistidos; estimador fijo, hasta2000sesiones de2h y13meses agregados. Panel privado mensual yCSV, sin inventar histórico ni inferir ventas de clics. Enlaces compartibles ?pieza=ID abren producto directo y evitan carga3D inicial. No crear ni automatizar cuentas Marketplace.

