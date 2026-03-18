import json
import paho.mqtt.client as mqtt
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

BROKER = "broker.emqx.io"
PORT = 1883
USERNAME = "CSP26"
PASSWORD = "CSP26"

# Standardized status naming
state = {
    "f0A": "empty",
    "f0B": "empty",
    "f1": "empty",
    "f2": "empty",
}


def on_connect(client, userdata, flags, rc):
    print("✅ MQTT connected:", rc)

    client.subscribe("apsis/parking/floor0")
    client.subscribe("apsis/parking/floor1")
    client.subscribe("apsis/parking/floor2")


def on_message(client, userdata, msg):
    global state

    raw_payload = msg.payload.decode().strip()
    topic = msg.topic

    print(f"📩 Topic: {topic} | Payload: {raw_payload}")

    if not raw_payload:
        return

    try:
        data = json.loads(raw_payload)
    except json.JSONDecodeError:
        print("⚠ Ignored non-JSON message")
        return

    # ---- Floor 0 ----
    if topic == "apsis/parking/floor0" and "slots" in data:
        for slot in data["slots"]:
            slot_id = slot.get("id")
            slot_status = slot.get("status", "").lower()

            if slot_id == "A":
                state["f0A"] = "occupied" if slot_status == "parked" else "empty"
            elif slot_id == "B":
                state["f0B"] = "occupied" if slot_status == "parked" else "empty"

    # ---- Floor 1 ----
    elif topic == "apsis/parking/floor1" and "status" in data:
        state["f1"] = "occupied" if data["status"].lower() == "parked" else "empty"

    # ---- Floor 2 ----
    elif topic == "apsis/parking/floor2" and "status" in data:
        state["f2"] = "occupied" if data["status"].lower() == "parked" else "empty"

    # 🔥 Get channel layer INSIDE function (important)
    channel_layer = get_channel_layer()

    print("📡 Broadcasting state:", state)

    async_to_sync(channel_layer.group_send)(
        "parking",
        {
            "type": "parking_update",
            "state": state.copy()  # send copy for safety
        }
    )


def start_mqtt():
    client = mqtt.Client(client_id="django_dashboard")
    client.username_pw_set(USERNAME, PASSWORD)

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, 60)
    client.loop_start()