from sqlalchemy import create_engine, Table, Column, Integer, String, MetaData, LargeBinary, text
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:123456@localhost:5432/faceLogin")
SCHEMA = "public"

engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)
metadata = MetaData(schema=SCHEMA)

# Alteração da tabela para adicionar o campo CPF
users = Table(
    "users", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("username", String, unique=True, nullable=False),
    Column("face_encoding", LargeBinary, nullable=False),
    Column("cpf", String(11), unique=True, nullable=False)  # Coluna de CPF
)

SessionLocal = sessionmaker(bind=engine, future=True)

# 🚨 Esta função precisa existir!
def init_db():
    metadata.create_all(engine, checkfirst=True)

def add_user(username, encoding_bytes, cpf):
    with SessionLocal() as session:
        # Inserindo o usuário na tabela
        session.execute(users.insert().values(username=username, face_encoding=encoding_bytes, cpf=cpf))
        session.commit()  # Comitando a transação para persistir no banco

def get_all_users():
    with SessionLocal() as session:
        # Selecionando todos os usuários
        result = session.execute(users.select()).fetchall()
        return result
