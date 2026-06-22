import time
from django.db import OperationalError, InterfaceError, connection


class DatabaseRetryMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ultimo_error = None

        for intento in range(1, 5):
            try:
                return self.get_response(request)

            except (OperationalError, InterfaceError) as e:
                ultimo_error = e
                print(f"BD pausada o conexión caída. Reintento {intento}/4")

                connection.close()
                time.sleep(10)

        raise ultimo_error