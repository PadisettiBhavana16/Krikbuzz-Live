from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.websocket_manager import manager

router = APIRouter()


@router.websocket("/ws/matches/{match_id}")
async def websocket_endpoint(websocket: WebSocket, match_id: int):

    await manager.connect(websocket, match_id)

    try:
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        pass

    finally:
        manager.disconnect(websocket, match_id)