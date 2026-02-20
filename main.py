from fastapi import FastAPI
import uvicorn
from kahoot.api import(answer_option,auth,game_event,game_session,game_summary,guestions,guestion_state,quiz,user,
                       player_answer,player)
from kahoot.websocket.router import ws_router
from kahoot.admin.setup import setup_admin


kahoot_app = FastAPI(title='Kahoot')
kahoot_app.include_router(user.user_router)
kahoot_app.include_router(answer_option.answer_option_router)
kahoot_app.include_router(game_event.game_event_router)
kahoot_app.include_router(game_session.game_session_router)
kahoot_app.include_router(game_summary.game_summary_router)
kahoot_app.include_router(player.player_router)
kahoot_app.include_router(player_answer.player_answer_router)
kahoot_app.include_router(guestions.question_router)
kahoot_app.include_router(guestion_state.question_stat_router)
kahoot_app.include_router(quiz.quiz_router)
kahoot_app.include_router(auth.auth_router)
kahoot_app.include_router(ws_router)

setup_admin(kahoot_app)




if __name__ == '__main__':
    uvicorn.run(kahoot_app ,host='127.0.0.1', port=8000)



