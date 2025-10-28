import datetime
from http import HTTPStatus

from django.http import HttpRequest, HttpResponse


class TemporaryControlMiddlewares:
    def __init__(self, get_response):
        self.get_response = get_response
        self.clients = dict()

    def __call__(self, request: HttpRequest):
        current_time = datetime.datetime.now()
        client_ip = request.META.get('REMOTE_ADDR')
        # Чистим словарь времени последнего запроса
        self.clients = { ip: last_request for ip, last_request in self.clients.items()
                         if current_time - last_request <= datetime.timedelta(seconds=3)}
        # Отсеиваем всех, кто "трындит"
        if (client_ip in self.clients and
                current_time - self.clients[client_ip] <= datetime.timedelta(seconds=2)):
            self.clients[client_ip] = current_time
            return HttpResponse("Temporary error. Please wait 2 seconds.", status=HTTPStatus.TOO_MANY_REQUESTS)
        # Обслуживаем адекватных
        self.clients[client_ip] = current_time
        response = self.get_response(request)
        return response