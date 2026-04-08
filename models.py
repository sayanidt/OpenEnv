from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict

class Ticket(BaseModel):
    id: str
    customer_id: str
    subject: str
    body: str
    status: Literal["open", "escalated", "closed"] = "open"

class Order(BaseModel):
    id: str
    customer_id: str
    total_amount: float
    days_since_purchase: int
    status: Literal["shipped", "delivered", "processing", "refunded"]

class KnowledgeBaseArticle(BaseModel):
    id: str
    title: str
    content: str

class Observation(BaseModel):
    open_tickets: List[Ticket]
    search_results: str = Field("", description="Results from the last search action (Orders or KB)")
    recent_errors: List[str]
    time_steps_left: int

class Action(BaseModel):
    action_type: Literal[
        "search_orders", 
        "search_kb", 
        "issue_refund", 
        "send_reply", 
        "escalate_ticket", 
        "close_ticket", 
        "done",
        "noop"
    ] = Field(..., description="The action to perform.")
    
    target_id: Optional[str] = Field(None, description="Ticket ID, Customer ID, or Order ID depending on the action.")
    query: Optional[str] = Field(None, description="Search query for KB, or text for a reply.")
    amount: Optional[float] = Field(None, description="Amount to refund (only used for issue_refund).")

class Reward(BaseModel):
    score: float = Field(0.0, description="The score from 0.0 to 1.0 representing task completion status.")
    is_partial: bool = Field(True, description="Whether this represents an intermediate score.")
    message: str = Field("", description="A message explaining the current score.")
