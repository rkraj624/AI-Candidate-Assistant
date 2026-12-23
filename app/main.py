import json
from fastapi import FastAPI
from pathlib import Path
from fastapi.responses import StreamingResponse
from fastapi import HTTPException

from app.config import client, MODEL
from app.prompts import SYSTEM_PROMPT
from app.schema import ChatRequest, ChatMessage
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AI Candidate Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://rkraj-portfolio.vercel.app/"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CANDIDATE_FILE = Path(__file__).resolve().parent / "candidate.json"

def load_candidate():
    with open(CANDIDATE_FILE, "r") as file:
        return json.load(file)


@app.get("/")
def health_check():
    return {"status": "running"}



@app.post("/chat")
def chat(chat_request: ChatRequest):

    candidate_data = load_candidate()
    question = chat_request.question

    system_prompt = SYSTEM_PROMPT.format(
        candidate_data=json.dumps(candidate_data, indent=2)
    )

    # Build conversation context
    messages = [
        {"role": "system", "content": system_prompt}
    ]

    messages.extend(
        message.model_dump()
        for message in chat_request.history
    )

    messages.append({
        "role": "user",
        "content": question
    })

    print(json.dumps(messages, indent=2))

    # Call Groq
    try:
        stream = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            stream=True
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate response"
        )

    def generate():
        for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                yield content

    return StreamingResponse(
        generate(),
        media_type="text/plain"
    )
