from django.apps import AppConfig
import threading


class ParkingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "parking"

    def ready(self):
        from parking.mqtt_client import start_mqtt

        thread = threading.Thread(target=start_mqtt)
        thread.daemon = True
        thread.start()

        print("✅ MQTT Thread Started")