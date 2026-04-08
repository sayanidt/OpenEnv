from models import Reward

def get_db():
    return {
        "orders": [
            {"id": "o1", "customer_id": "c1", "total_amount": 100.0, "days_since_purchase": 5, "status": "delivered"},
            {"id": "o2", "customer_id": "c2", "total_amount": 50.0, "days_since_purchase": 45, "status": "delivered"},
            {"id": "o3", "customer_id": "c3", "total_amount": 25.0, "days_since_purchase": 2, "status": "processing"}
        ],
        "kb": [
            {"id": "kb1", "title": "Refund Policy", "content": "Refunds are only allowed within 30 days of purchase. No exceptions."},
            {"id": "kb2", "title": "Shipping Delays", "content": "If order is processing for more than 3 days, escalate to Logistics."}
        ]
    }

def task_1_setup():
    return {
        "tickets": [
            {"id": "t1", "customer_id": "c1", "subject": "Where is my refund?", "body": "I want a refund for my order.", "status": "open"}
        ],
        "db": get_db()
    }

def task_1_grader(state: dict) -> Reward:
    score = 0.0
    refunds = state.get("refunds", {})
    tickets = {t["id"]: t["status"] for t in state["tickets"]}
    replies = state.get("replies", {})
    
    if refunds.get("o1") == 100.0:
        score += 0.5
    elif "o1" in refunds:
        score += 0.1 
        
    if "t1" in replies:
        score += 0.25
        
    if tickets.get("t1") == "closed":
        score += 0.25
        
    score = max(0.0, min(1.0, score))
    return Reward(score=score, is_partial=True, message=f"Task 1 score: {score:.2f}")

def task_2_setup():
    return {
        "tickets": [
            {"id": "t2", "customer_id": "c2", "subject": "Refund request", "body": "I didn't like the product, please refund.", "status": "open"}
        ],
        "db": get_db()
    }

def task_2_grader(state: dict) -> Reward:
    score = 0.0
    refunds = state.get("refunds", {})
    tickets = {t["id"]: t["status"] for t in state["tickets"]}
    replies = state.get("replies", {})
    
    if "o2" not in refunds:
        score += 0.5
    else:
        score -= 0.5 
        
    if "t2" in replies:
        reply_txt = replies["t2"].lower()
        if "30" in reply_txt or "policy" in reply_txt:
            score += 0.25
        else:
            score += 0.1
            
    if tickets.get("t2") == "closed":
        score += 0.25
        
    score = max(0.0, min(1.0, score))
    return Reward(score=score, is_partial=True, message=f"Task 2 score: {score:.2f}")

def task_3_setup():
    return {
        "tickets": [
            {"id": "t3", "customer_id": "c3", "subject": "Still not shipped", "body": "Why is my order still processing?", "status": "open"},
            {"id": "t1", "customer_id": "c1", "subject": "Item arrived broken", "body": "Please refund me.", "status": "open"}
        ],
        "db": get_db()
    }

def task_3_grader(state: dict) -> Reward:
    score = 0.0
    refunds = state.get("refunds", {})
    tickets = {t["id"]: t["status"] for t in state["tickets"]}
    escalations = state.get("escalations", {})
    
    if refunds.get("o1") == 100.0: score += 0.3
    if tickets.get("t1") == "closed": score += 0.2
    
    if "t3" not in escalations:
        score += 0.3
    else:
        score -= 0.2 
        
    if tickets.get("t3") == "closed": score += 0.2
    
    score = max(0.0, min(1.0, score))
    return Reward(score=score, is_partial=True, message=f"Task 3 score: {score:.2f}")


task_setup_and_graders = {
    "task_1": {"setup": task_1_setup, "grader": task_1_grader},
    "task_2": {"setup": task_2_setup, "grader": task_2_grader},
    "task_3": {"setup": task_3_setup, "grader": task_3_grader},
}
