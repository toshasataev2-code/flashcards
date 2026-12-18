from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Flashcard

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FlashCards API",
    description="API для создания и изучения карточек",
    version="1.0.0"
)


class FlashcardCreate(BaseModel):
    question: str
    answer: str


class FlashcardResponse(BaseModel):
    id: int
    question: str
    answer: str

    model_config = ConfigDict(from_attributes=True)


class AnswerCheck(BaseModel):
    answer: str


@app.get("/")
def home():
    return {"message": "Welcome to FlashCards API!"}


@app.get("/cards", response_model=list[FlashcardResponse])
def get_cards(db: Session = Depends(get_db)):
    return db.query(Flashcard).all()


@app.post("/cards", response_model=FlashcardResponse)
def create_card(card: FlashcardCreate, db: Session = Depends(get_db)):
    new_card = Flashcard(
        question=card.question,
        answer=card.answer
    )
    db.add(new_card)
    db.commit()
    db.refresh(new_card)
    return new_card


@app.get("/cards/{card_id}", response_model=FlashcardResponse)
def get_card(card_id: int, db: Session = Depends(get_db)):
    card = db.query(Flashcard).filter(
        Flashcard.id == card_id
    ).first()

    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")

    return card


@app.put("/cards/{card_id}", response_model=FlashcardResponse)
def update_card(
    card_id: int,
    data: FlashcardCreate,
    db: Session = Depends(get_db)
):
    card = db.query(Flashcard).filter(
        Flashcard.id == card_id
    ).first()

    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")

    card.question = data.question
    card.answer = data.answer
    db.commit()
    db.refresh(card)

    return card


@app.delete("/cards/{card_id}")
def delete_card(card_id: int, db: Session = Depends(get_db)):
    card = db.query(Flashcard).filter(
        Flashcard.id == card_id
    ).first()

    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")

    db.delete(card)
    db.commit()

    return {"message": "Card deleted successfully"}


@app.post("/cards/{card_id}/check")
def check_answer(
    card_id: int,
    data: AnswerCheck,
    db: Session = Depends(get_db)
):
    card = db.query(Flashcard).filter(
        Flashcard.id == card_id
    ).first()

    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")

    is_correct = (
        data.answer.strip().casefold()
        == card.answer.strip().casefold()
    )

    return {
        "correct": is_correct,
        "message": "Correct answer!" if is_correct else "Incorrect answer!"
    }