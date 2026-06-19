import json
from channels.generic.websocket import AsyncWebsocketConsumer

class FarmConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.farm_id = self.scope['url_route']['kwargs']['farm_id']
        self.farm_group_name = f'farm_{self.farm_id}'

        # Join farm group
        await self.channel_layer.group_add(
            self.farm_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave farm group
        await self.channel_layer.group_discard(
            self.farm_group_name,
            self.channel_name
        )

    # Receive message from farm group
    async def farm_message(self, event):
        message = event['message']

        # Send message to WebSocket
        await self.send(text_data=json.dumps(message))
