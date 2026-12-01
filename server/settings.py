"""Editable site defaults. Commercial terms remain explicit, never fabricated."""
DEFAULT_SETTINGS = {
    "brand": {"name": "BOLETA", "accent": "#60328A", "logo": "/images/boleta-logo.webp"},
    "hero": {"eyebrow": "EST. 2022 — BARQUISIMETO", "title": "MODA\nOBJETOS\nIDEAS", "description": "Ropa, accesorios e importados. Diseño web para marcas que piensan diferente.", "cta": "Explorar catálogo", "image": "/images/hero-glasses.webp", "secondary_image": "/images/hero-ring.webp", "backdrop": "/images/hero-v2-ground.webp", "poster": "/images/hero-v2-poster.webp"},
    "fonts": {"heading": "Barlow Condensed", "body": "Manrope", "hero": "Georgia"},
    "copy": {
        "radio_title": "BOLETA RADIO", "radio_description": "SONIDOS PARA UN MUNDO DIFERENTE.",
        "how_eyebrow": "SIN VUELTAS / ASÍ FUNCIONA", "how_title": "TU ESTILO.\nTU SELECCIÓN.",
        "how_step1_title": "Encuentra tu pieza", "how_step1_text": "Explora el archivo y revisa las fotos y variantes.",
        "how_step2_title": "Arma tu selección", "how_step2_text": "Escoge talla o variante y añade lo que va contigo.",
        "how_step3_title": "Conversemos", "how_step3_text": "Confirma disponibilidad, entrega y condiciones por WhatsApp antes de pagar.",
        "community_eyebrow": "NO TE PIERDAS EL SIGUIENTE ARCHIVO.", "community_title": "QUÉDATE EN\nLA FRECUENCIA.",
        "community_description": "Déjanos tu contacto para responder tu consulta. Tú decides si también quieres novedades.",
        "benefits_title": "TU NEGOCIO, MÁS FÁCIL DE EXPLORAR.",
        "benefit1_title": "Tu catálogo, siempre a mano", "benefit1_text": "Comparte un enlace con tus fotos, precios y variantes ordenados.",
        "benefit2_title": "Consultas más claras", "benefit2_text": "Recibe por WhatsApp la selección que el cliente preparó.",
        "benefit3_title": "Actualiza sin editar código", "benefit3_text": "Cambia fotos, productos y frases desde tu propio panel.",
        "benefit4_title": "Una experiencia con tu identidad", "benefit4_text": "Diseño para teléfono y métricas opcionales para seguir mejorando.",
        "archive_title": "TU PRÓXIMA\nPIEZA.", "archive_description": "Encuentra lo que va contigo. Arma tu selección y hablamos.",
    },
    "site_sections": {"order": ["catalog", "radio", "categories", "studio", "how", "faq", "community"], "hidden": []},
    "logistics": {"label": "Disponible en Venezuela", "estimated_arrival": "", "note": "Entrega personal en Barquisimeto, delivery o envío nacional. Costo y plazo por confirmar."},
    "contacts": {"store_whatsapp": "584245314215", "studio_whatsapp": "573215885381"},
    "radio": {"playlist_url": "https://open.spotify.com/playlist/7JwsCKwcOZGfaWoJu8guQn"},
    "studio": {"title": "TU NEGOCIO. OTRA DIMENSIÓN.", "description": "Webs, automatización y experiencias digitales por Digital Solution.", "cta": "¿Quieres una página web así para tu negocio?", "url": "https://digital-solution-page.vercel.app", "logo": "/images/digital-solution-logo.webp"},
    "faq": [{"question": "¿Cómo comprar?", "answer": "Añade tus piezas, elige entrega en el carrito y pide los datos para el pago completo por WhatsApp."}, {"question": "¿Cómo recibo mi compra?", "answer": "La mercancía ya está en Venezuela. Elige la modalidad de entrega en el carrito."}, {"question": "¿Cómo elijo mi talla?", "answer": "Consulta las medidas y confírmalas por WhatsApp antes de comprar."}],
    "payment": {"deposit_percent": 100, "bcv_rate": None, "bcv_date": "", "usdt_rate": None, "usdt_date": "", "conversion_mode": "bcv"},
    "rewards": {"enabled": False, "terms": "", "prizes": []},
}
ALLOWED_FONTS = {"Arial", "Arial Black", "Helvetica", "Georgia", "Courier New", "Impact", "Verdana", "Trebuchet MS", "system-ui", "Manrope", "DM Mono", "Barlow Condensed"}

