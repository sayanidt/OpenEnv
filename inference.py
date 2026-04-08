import os
import textwrap
from typing import List, Optional
import openai
from env import EcommerceSupportEnv
from models import Action

def log_start(task: str, env: str, model: str) -> None:
    print(f"[START] task={task} env={env} model={model}", flush=True)

def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]) -> None:
    error_val = error if error else "null"
    done_val = str(done).lower()
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={done_val} error={error_val}",
        flush=True,
    )

def log_end(success: bool, steps: int, score: float, rewards: List[float]) -> None:
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(f"[END] success={str(success).lower()} steps={steps} score={score:.3f} rewards={rewards_str}", flush=True)

def run_inference(task_id: str):
    api_base_url = os.environ.get("API_BASE_URL", "https://router.huggingface.co/v1")
    model_name = os.environ.get("MODEL_NAME", "Qwen/Qwen2.5-72B-Instruct")
    hf_token = os.environ.get("HF_TOKEN") or os.environ.get("API_KEY")

    if not hf_token:
        print(f"Missing HF_TOKEN, skipping inference for {task_id}.")
        return 0.0

    client = openai.Client(
        api_key=hf_token,
        base_url=api_base_url
    )
    
    env = EcommerceSupportEnv(task_id=task_id)
    obs = env.reset()
    benchmark_name = "ecommerce-support-env"
    
    log_start(task=task_id, env=benchmark_name, model=model_name)
    
    system_prompt = textwrap.dedent(
        """
        You are an AI Customer Support Agent for an e-commerce company.
        Review the open tickets, then systematically resolve them using your tools.
        1. Start by using search_orders based on the ticket's customer_id.
        2. Query the search_kb for any policies.
        3. Take actions: issue_refund ONLY if within limits, escalate_ticket if necessary, and send_reply.
        4. Always close_ticket when finished.
        5. Output 'done' when the inbox is empty.
        """
    ).strip()
    
    messages = [{"role": "system", "content": system_prompt}]
    
    rewards: List[float] = []
    steps_taken = 0
    score = 0.0
    success = False
    
    try:
        for step in range(1, 16): # Max 15 steps
            steps_taken = step
            obs_json = obs.model_dump_json() # Don't indent to save tokens
            messages.append({"role": "user", "content": f"Observation: {obs_json}"})
            
            error_val = None
            try:
                response = client.beta.chat.completions.parse(
                    model=model_name,
                    messages=messages,
                    response_format=Action,
                    temperature=0.0
                )
                action = response.choices[0].message.parsed
            except Exception as e:
                error_val = str(e)
                action = Action(action_type="done") # Fallback to exit on crash
            
            if not error_val:
                messages.append({"role": "assistant", "content": action.model_dump_json()})
            
            obs, reward, done, info = env.step(action)
            r_val = reward.score if reward else 0.0
            rewards.append(r_val)
            
            # Format action string nicely for STDOUT removing spaces for strict single-word formatting if preferred
            action_str = f"{action.action_type}({action.target_id or ''})"
            if action.action_type == "issue_refund":
                action_str += f"-{action.amount or 0}"
                
            # Grab internal errors from env observation block
            if not error_val and obs.recent_errors:
                error_val = " | ".join(obs.recent_errors)
                
            log_step(step=step, action=action_str, reward=r_val, done=done, error=error_val)
            
            if done:
                score = r_val
                break
                
        success = score >= 1.0 # 1.0 is max points
    except Exception as e:
        print(f"[DEBUG] Runtime error: {e}", flush=True)
    finally:
        try:
            env.close()
        except:
            pass
        log_end(success=success, steps=steps_taken, score=score, rewards=rewards)
        return score

if __name__ == "__main__":
    if not os.environ.get("HF_TOKEN") and not os.environ.get("API_KEY"):
        print("Please set your HF_TOKEN or API_KEY to run inference.")
    else:
        run_inference("task_1")
        run_inference("task_2")
        run_inference("task_3")
