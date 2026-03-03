from fastapi import FastAPI
from pydantic import BaseModel
from transformers import MusicgenForConditionalGeneration, AutoProcessor
import torch
import scipy.io.wavfile as wav
import uuid

app = FastAPI()

device = "cuda" if torch.cuda.is_available() else "cpu"

processor = AutoProcessor.from_pretrained("facebook/musicgen-small")
model = MusicgenForConditionalGeneration.from_pretrained(
    "facebook/musicgen-small"
).to(device)

class Prompt(BaseModel):
    prompt: str

@app.post("/generate/")
def generate_music(data: Prompt):

    inputs = processor(
        text=[data.prompt],
        return_tensors="pt"
    ).to(device)

    audio = model.generate(**inputs, max_new_tokens=256)

    filename = f"{uuid.uuid4()}.wav"

    wav.write(
        filename,
        rate=32000,
        data=audio[0, 0].cpu().detach().numpy()
    )

    return {"audio_url": f"http://localhost:8001/{filename}"}