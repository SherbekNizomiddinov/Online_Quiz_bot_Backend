from pydantic import BaseModel


class SaveResultRequest(BaseModel):
    telegram_id: int
    full_name: str
    username: str | None = None
    quiz_type: int
    correct_answers: int
    wrong_answers: int
    total_questions: int
    score: int