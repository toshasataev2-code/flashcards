
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Адрес нашей базы данных
DATABASE_URL = "sqlite:///./flashcards.db"

# Создание подключения
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Создание сессий для работы с БД
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Базовый класс моделей
Base = declarative_base()


# Получение подключения к базе данных
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
