from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uuid
from env import EcommerceSupportEnv
from models import Action, Observation, Reward

app = FastAPI(title="Ecommerce Support OpenEnv API")

envs = {}

class InitRequest(BaseModel):
    task_id: str = "task_1"
    
class InitResponse(BaseModel):
    session_id: str
    observation: Observation

@app.post("/reset", response_model=InitResponse)
def reset_env(req: InitRequest):
    env = EcommerceSupportEnv(task_id=req.task_id)
    session_id = str(uuid.uuid4())
    envs[session_id] = env
    obs = env.reset()
    return InitResponse(session_id=session_id, observation=obs)

class StepRequest(BaseModel):
    session_id: str
    action: Action

class StepResponse(BaseModel):
    observation: Observation
    reward: Reward
    done: bool
    info: dict

@app.post("/step", response_model=StepResponse)
def step_env(req: StepRequest):
    env = envs.get(req.session_id)
    if not env:
        raise HTTPException(status_code=404, detail="Session not found")
    obs, reward, done, info = env.step(req.action)
    return StepResponse(observation=obs, reward=reward, done=done, info=info)

@app.get("/state/{session_id}")
def state_env(session_id: str):
    env = envs.get(session_id)
    if not env:
        raise HTTPException(status_code=404, detail="Session not found")
    return env.state()

@app.get("/")
def root():
    return {"message": "Ecommerce Support OpenEnv is running. See /docs for the API."}
