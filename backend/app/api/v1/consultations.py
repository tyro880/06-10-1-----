import json
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db, async_session_factory
from app.dependencies import get_current_user
from app.models.user import User
from app.models.consultation import ConsultationStatus, MessageType
from app.schemas.consultation import ConsultationCreate, ConsultationResponse, ConsultationStatusUpdate, ConsultationListResponse
from app.services import consultation_service

router = APIRouter()


@router.post("/", response_model=ConsultationResponse, status_code=201)
async def create_consultation(
    data: ConsultationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await consultation_service.create_consultation(db, current_user, data.model_dump(exclude_unset=True))


@router.get("/", response_model=ConsultationListResponse)
async def list_consultations(
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = await consultation_service.list_consultations(db, current_user, page, page_size)
    return ConsultationListResponse(items=items, total=total)


@router.put("/{consultation_id}/status", response_model=ConsultationResponse)
async def update_status(
    consultation_id: int,
    data: ConsultationStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await consultation_service.update_consultation_status(db, consultation_id, current_user, data.status)


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, consultation_id: int):
        await websocket.accept()
        if consultation_id not in self.active_connections:
            self.active_connections[consultation_id] = []
        self.active_connections[consultation_id].append(websocket)

    def disconnect(self, websocket: WebSocket, consultation_id: int):
        if consultation_id in self.active_connections:
            self.active_connections[consultation_id].remove(websocket)

    async def broadcast(self, consultation_id: int, message: dict):
        if consultation_id in self.active_connections:
            for connection in self.active_connections[consultation_id]:
                await connection.send_json(message)


manager = ConnectionManager()


@router.websocket("/ws/{consultation_id}")
async def websocket_chat(websocket: WebSocket, consultation_id: int):
    await manager.connect(websocket, consultation_id)
    try:
        while True:
            data = await websocket.receive_text()
            msg_data = json.loads(data)
            sender_id = msg_data.get("sender_id")
            content = msg_data.get("content", "")
            msg_type = MessageType(msg_data.get("type", "text"))

            async with async_session_factory() as db:
                message = await consultation_service.add_message(db, consultation_id, sender_id, content, msg_type)
                await db.commit()

            await manager.broadcast(consultation_id, {
                "id": message.id,
                "sender_id": sender_id,
                "content": content,
                "type": msg_type.value,
                "created_at": message.created_at.isoformat(),
            })
    except WebSocketDisconnect:
        manager.disconnect(websocket, consultation_id)
