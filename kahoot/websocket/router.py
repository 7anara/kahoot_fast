from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from kahoot.db.database import SessionLocal
from kahoot.db.models import GameSession, Player, GameSummary
from kahoot.db.schema import GameStatus
from .manager import manager
from .events import handle_answer, handle_player_joined, handle_player_left
from datetime import datetime
import uuid

ws_router = APIRouter()


@ws_router.websocket("/ws/game/{pin}")
async def game_websocket(websocket: WebSocket, pin: str):
    db = SessionLocal()
    try:
        session = db.query(GameSession).filter(GameSession.pin_code == pin).first()
        if not session:
            await websocket.accept()
            await websocket.send_json({"event": "error", "message": "Invalid PIN"})
            await websocket.close()
            return

        await manager.connect(websocket, pin)

        data = await websocket.receive_json()
        role = data.get("role")
        player = None

        if role == "player":
            nickname = data.get("nickname")
            if not nickname:
                await manager.send_personal(websocket, {"event": "error", "message": "Nickname is required"})
                await websocket.close()
                return

            existing = db.query(Player).filter(
                Player.game_session_id == session.id,
                Player.nickname == nickname
            ).first()
            if existing:
                await manager.send_personal(websocket, {"event": "error", "message": "This nickname is taken"})
                await websocket.close()
                return

            player = Player(
                id=uuid.uuid4(),
                game_session_id=session.id,
                nickname=nickname
            )
            db.add(player)
            db.commit()

            await manager.send_personal(websocket, {
                "event": "joined",
                "player_id": str(player.id),
                "nickname": nickname
            })
            await handle_player_joined(pin, player, db, manager)

        elif role == "host":
            await manager.send_personal(websocket, {
                "event": "host_joined",
                "pin": pin,
                "status": session.status
            })

        while True:
            data = await websocket.receive_json()
            event_type = data.get("type")

            if event_type == "start_game":
                session.status = GameStatus.active
                db.commit()
                await manager.broadcast(pin, {"event": "game_started"})

            elif event_type == "next_question":
                questions = sorted(session.quiz.questions, key=lambda q: q.order_index)
                idx = session.current_question_index

                if idx >= len(questions):
                    await manager.broadcast(pin, {"event": "error", "message": "No more questions"})
                    continue

                question = questions[idx]
                session.current_question_index += 1
                session.question_started_at = datetime.utcnow()
                db.commit()

                options = [{"id": o.id, "text": o.text} for o in question.answer_options]

                await manager.broadcast(pin, {
                    "event": "question_started",
                    "question_id": question.id,
                    "text": question.text,
                    "type": question.type,
                    "options": options,
                    "time_limit": question.time_limit_sec
                })

            elif event_type == "answer":
                if player:
                    await handle_answer(websocket, pin, str(player.id), data, db, manager, session)

            elif event_type == "finish_game":
                session.status = GameStatus.finished
                session.finished_at = datetime.utcnow()

                players = db.query(Player).filter(
                    Player.game_session_id == session.id
                ).order_by(Player.total_score.desc()).all()

                winner = players[0] if players else None
                avg_score = sum(p.total_score for p in players) / len(players) if players else 0

                summary = GameSummary(
                    game_session_id=session.id,
                    total_players=len(players),
                    winner_nickname=winner.nickname if winner else None,
                    average_score=avg_score
                )
                db.add(summary)
                db.commit()

                leaderboard = await manager.get_leaderboard(pin)
                await manager.broadcast(pin, {
                    "event": "game_finished",
                    "winner": winner.nickname if winner else None,
                    "leaderboard": [
                        {"player_id": uid.decode(), "score": sc}
                        for uid, sc in leaderboard
                    ]
                })

    except WebSocketDisconnect:
        manager.disconnect(websocket, pin)
        if player:
            await handle_player_left(pin, str(player.id), db, manager, session.id)
    finally:
        db.close()