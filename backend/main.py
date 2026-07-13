import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
from routers import interactions, chat

load_dotenv()

# Creates the `interactions` table if it doesn't exist yet.
# For a real project you'd use Alembic migrations; a single create_all()
# is fine for this assignment's scope.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI-First CRM - HCP Module API")

FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interactions.router)
app.include_router(chat.router)


@app.get("/")
def health_check():
    return {"status": "ok", "service": "hcp-crm-backend"}
