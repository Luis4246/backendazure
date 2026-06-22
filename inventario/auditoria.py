import uuid
from django.utils import timezone

from .cosmos import obtener_contenedor_cosmos


def registrar_evento(usuario=None, rol=None, tipo='EVENTO', descripcion='', detalle=None):
    try:
        container = obtener_contenedor_cosmos()

        evento = {
            "id": str(uuid.uuid4()),
            "usuario": usuario or "anonimo",
            "rol": rol or "SIN_ROL",
            "tipo": tipo,
            "descripcion": descripcion,
            "detalle": detalle or {},
            "fecha": timezone.now().isoformat(),
        }

        container.upsert_item(evento)

    except Exception as e:
        print(f"Error registrando evento en Cosmos DB: {e}")