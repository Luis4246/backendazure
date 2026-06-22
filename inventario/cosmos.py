from django.conf import settings
from azure.cosmos import CosmosClient


def obtener_contenedor_cosmos():
    client = CosmosClient(
        settings.COSMOS_ENDPOINT,
        credential=settings.COSMOS_KEY
    )

    database = client.get_database_client(settings.COSMOS_DATABASE)
    container = database.get_container_client(settings.COSMOS_CONTAINER)

    return container