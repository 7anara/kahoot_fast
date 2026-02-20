from kahoot.db.database import redis_client
from fastapi import WebSocket
from typing import Dict, List


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
        self.redis = redis_client

    async def connect(self, websocket: WebSocket, pin: str):
        await websocket.accept()
        if pin not in self.active_connections:
            self.active_connections[pin] = []
        self.active_connections[pin].append(websocket)

    def disconnect(self, websocket: WebSocket, pin: str):
        if pin in self.active_connections:
            self.active_connections[pin].remove(websocket)

    async def broadcast(self, pin: str, message: dict):
        await self.redis.publish(f"game:{pin}", str(message))
        connections = self.active_connections.get(pin, [])
        for connection in connections:
            await connection.send_json(message)

    async def send_personal(self, websocket: WebSocket, message: dict):
        await websocket.send_json(message)

    async def save_game_state(self, pin: str, data: dict):
        await self.redis.hset(f"game:{pin}:state", mapping=data)
        await self.redis.expire(f"game:{pin}:state", 3600)

    async def get_game_state(self, pin: str):
        return await self.redis.hgetall(f"game:{pin}:state")

    async def save_score(self, pin: str, player_id: str, score: int):
        await self.redis.zadd(f"game:{pin}:scores", {player_id: score})

    async def get_leaderboard(self, pin: str):
        return await self.redis.zrevrange(
            f"game:{pin}:scores", 0, -1, withscores=True
        )


manager = ConnectionManager()