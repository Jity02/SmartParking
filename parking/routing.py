from django.urls import re_path
from .consumers import ParkingConsumer

websocket_urlpatterns = [
    re_path(r"ws/parking/$", ParkingConsumer.as_asgi()),
]