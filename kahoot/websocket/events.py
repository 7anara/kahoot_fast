from sqlalchemy.orm import Session
from kahoot.db.models import Player, PlayerAnswer, GameEvent, QuestionStat, AnswerOption
from datetime import datetime


async def handle_answer(websocket, pin: str, player_id: str, data: dict, db: Session, manager, session):
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        await manager.send_personal(websocket, {
            "event": "error",
            "message": "Not found Player!"
        })
        return

    question_id = data.get("question_id")
    option_id = data.get("option_id")

    elapsed_ms = int((datetime.utcnow() - session.question_started_at).total_seconds() * 1000)
    current_question = session.quiz.questions[session.current_question_index - 1]

    if elapsed_ms > current_question.time_limit_sec * 1000:
        await manager.send_personal(websocket, {
            "event": "answer_result",
            "is_correct": False,
            "points_awarded": 0,
            "message": "Time is up!"
        })
        return

    option = db.query(AnswerOption).filter(AnswerOption.id == option_id).first()
    is_correct = option.is_correct if option else False

    remaining = current_question.time_limit_sec * 1000 - elapsed_ms
    points = int(current_question.points_base * (remaining / (current_question.time_limit_sec * 1000))) if is_correct else 0

    answer = PlayerAnswer(
        game_session_id=session.id,
        player_id=player.id,
        question_id=question_id,
        selected_option_id=option_id,
        answered_at=datetime.utcnow(),
        response_time_ms=elapsed_ms,
        is_correct=is_correct,
        points_awarded=points
    )
    db.add(answer)

    player.total_score += points
    db.commit()

    stat = db.query(QuestionStat).filter(QuestionStat.question_id == question_id).first()
    if stat:
        stat.times_answered += 1
        if is_correct:
            stat.correct_count += 1
        stat.average_time_ms = (stat.average_time_ms + elapsed_ms) // 2
        db.commit()

    await manager.redis.zadd(f"game:{pin}:scores", {str(player.id): player.total_score})

    await manager.send_personal(websocket, {
        "event": "answer_result",
        "is_correct": is_correct,
        "points_awarded": points,
        "total_score": player.total_score
    })

    leaderboard = await manager.get_leaderboard(pin)
    await manager.broadcast(pin, {
        "event": "leaderboard_update",
        "leaderboard": [
            {"player_id": uid.decode(), "score": sc}
            for uid, sc in leaderboard
        ]
    })


async def handle_player_joined(pin: str, player: Player, db: Session, manager):
    event = GameEvent(
        game_session_id=player.game_session_id,
        event_type="player_joined",
        description=f"{player.nickname} joined the game"
    )
    db.add(event)
    db.commit()

    await manager.redis.hset(f"game:{pin}:players", str(player.id), player.nickname)

    await manager.broadcast(pin, {
        "event": "lobby_update",
        "players": await get_players_list(pin, manager)
    })


async def handle_player_left(pin: str, player_id: str, db: Session, manager, session_id: int):
    event = GameEvent(
        game_session_id=session_id,
        event_type="player_left",
        description=f"Player {player_id} left the game"
    )
    db.add(event)
    db.commit()

    await manager.broadcast(pin, {
        "event": "player_left",
        "player_id": player_id
    })


async def get_players_list(pin: str, manager):
    players = await manager.redis.hgetall(f"game:{pin}:players")
    return [{"player_id": k.decode(), "nickname": v.decode()} for k, v in players.items()]