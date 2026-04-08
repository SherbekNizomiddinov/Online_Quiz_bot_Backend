from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func

from db import Base, engine, get_db
from models import User, GameResult
from schemas import SaveResultRequest
from questions import QUIZ_SETS

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Telegram Online Quiz API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/questions/{quiz_type}")
def get_questions(quiz_type: int):
    questions = QUIZ_SETS.get(quiz_type)
    if not questions:
        return {"success": False, "message": "Savollar topilmadi"}
    return {"success": True, "quiz_type": quiz_type, "questions": questions}


@app.post("/api/result")
def save_result(payload: SaveResultRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.telegram_id == payload.telegram_id).first()

    if not user:
        user = User(
            telegram_id=payload.telegram_id,
            full_name=payload.full_name,
            username=payload.username
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    result = GameResult(
        user_id=user.id,
        quiz_type=payload.quiz_type,
        correct_answers=payload.correct_answers,
        wrong_answers=payload.wrong_answers,
        total_questions=payload.total_questions,
        score=payload.score
    )
    db.add(result)
    db.commit()

    return {"success": True, "message": "Natija saqlandi"}


@app.get("/api/leaderboard")
def leaderboard(db: Session = Depends(get_db)):
    rows = (
        db.query(
            User.full_name,
            func.max(GameResult.score).label("best_score")
        )
        .join(GameResult, GameResult.user_id == User.id)
        .group_by(User.full_name)
        .order_by(func.max(GameResult.score).desc())
        .limit(10)
        .all()
    )

    result = [
        {"full_name": row.full_name, "score": int(row.best_score)}
        for row in rows
    ]

    return {"success": True, "leaders": result}