from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self.active_connections = {}

    async def connect(self, websocket: WebSocket, match_id: int):
        await websocket.accept()

        if match_id not in self.active_connections:
            self.active_connections[match_id] = []

        self.active_connections[match_id].append(websocket)

    def disconnect(self, websocket: WebSocket, match_id: int):
        connections = self.active_connections.get(match_id, [])

        if websocket in connections:
            connections.remove(websocket)

        if not connections:
            self.active_connections.pop(match_id, None)

    async def broadcast(self, match_id: int, message: dict):
        connections = self.active_connections.get(match_id, [])

        for connection in connections.copy():
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection, match_id)


manager = ConnectionManager()