import json
from channels.generic.websocket import AsyncWebsocketConsumer


class ParkingConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        # Join parking group
        await self.channel_layer.group_add("parking", self.channel_name)
        await self.accept()
        print("✅ WebSocket Connected")

    async def disconnect(self, close_code):
        # Leave parking group
        await self.channel_layer.group_discard("parking", self.channel_name)
        print("❌ WebSocket Disconnected")

    async def parking_update(self, event):
        # Safety check
        state = event.get("state", {})

        await self.send(text_data=json.dumps({
            "state": state
        }))