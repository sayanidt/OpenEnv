import json
from typing import Tuple
from models import Action, Observation, Reward, Ticket
from tasks import task_setup_and_graders

class EcommerceSupportEnv:
    def __init__(self, task_id="task_1"):
        if task_id not in task_setup_and_graders:
            raise ValueError(f"Unknown task {task_id}")
        self.task_id = task_id
        self._reset_state()

    def _reset_state(self):
        data = task_setup_and_graders[self.task_id]["setup"]()
        self.tickets = [Ticket(**t) for t in data["tickets"]]
        self.db = data["db"]
        self.refunds = {} # order_id -> amount
        self.replies = {} # ticket_id -> text
        self.escalations = {} # ticket_id -> dept
        self.recent_errors = []
        self.search_results = ""
        self.time_steps_left = 20
        self.done = False
        
    def reset(self) -> Observation:
        self._reset_state()
        return self._get_obs()

    def _get_obs(self) -> Observation:
        open_tickets = [t for t in self.tickets if t.status == "open"]
        return Observation(
            open_tickets=open_tickets,
            search_results=self.search_results,
            recent_errors=self.recent_errors,
            time_steps_left=self.time_steps_left
        )

    def state(self) -> dict:
        return {
            "tickets": [t.model_dump() for t in self.tickets],
            "refunds": self.refunds,
            "replies": self.replies,
            "escalations": self.escalations,
            "time_steps_left": self.time_steps_left,
            "done": self.done,
        }

    def _find_ticket(self, target_id: str):
        for t in self.tickets:
            if t.id == target_id:
                return t
        return None

    def _handle_action(self, action: Action):
        # Clear previous search context to force agents to keep state in memory or search again
        self.search_results = ""
        
        if action.action_type == "search_orders":
            if not action.target_id:
                self.recent_errors.append("search_orders requires target_id (customer_id)")
                return
            matching = [o for o in self.db["orders"] if o["customer_id"] == action.target_id]
            self.search_results = f"Orders for {action.target_id}: {json.dumps(matching)}"

        elif action.action_type == "search_kb":
            if not action.query:
                self.recent_errors.append("search_kb requires query")
                return
            
            # Simple keyword search
            query_word = action.query.lower()
            matching = [kb for kb in self.db["kb"] if query_word in kb["title"].lower() or query_word in kb["content"].lower()]
            if matching:
                self.search_results = f"KB Hits: {json.dumps(matching)}"
            else:
                self.search_results = "No KB articles found matching query."

        elif action.action_type == "issue_refund":
            if not action.target_id or action.amount is None:
                self.recent_errors.append("issue_refund requires target_id (order_id) and amount")
                return
            self.refunds[action.target_id] = action.amount
            self.search_results = f"Successfully issued refund of ${action.amount} for order {action.target_id}."

        elif action.action_type == "send_reply":
            if not action.target_id or not action.query:
                self.recent_errors.append("send_reply requires target_id (ticket_id) and query (text)")
                return
            t = self._find_ticket(action.target_id)
            if not t:
                self.recent_errors.append(f"Ticket {action.target_id} not found.")
                return
            self.replies[action.target_id] = action.query
            self.search_results = f"Reply sent to active ticket {action.target_id}."

        elif action.action_type == "escalate_ticket":
            if not action.target_id or not action.query:
                self.recent_errors.append("escalate_ticket requires target_id (ticket_id) and query (department)")
                return
            t = self._find_ticket(action.target_id)
            if t:
                t.status = "escalated"
                self.escalations[action.target_id] = action.query
            else:
                self.recent_errors.append(f"Ticket {action.target_id} not found.")

        elif action.action_type == "close_ticket":
            if not action.target_id:
                self.recent_errors.append("close_ticket requires target_id (ticket_id)")
                return
            t = self._find_ticket(action.target_id)
            if t:
                t.status = "closed"
            else:
                self.recent_errors.append(f"Ticket {action.target_id} not found.")

    def step(self, action: Action) -> Tuple[Observation, Reward, bool, dict]:
        if self.done:
            return self._get_obs(), Reward(score=0.0, is_partial=False, message="Episode already finished."), True, {}
            
        self.recent_errors.clear()
        
        if action.action_type == "done":
            self.done = True
        elif action.action_type != "noop":
            self._handle_action(action)
            
        self.time_steps_left -= 1
        if self.time_steps_left <= 0:
            self.done = True

        grader = task_setup_and_graders[self.task_id]["grader"]
        reward = grader(self.state())
        
        if reward.score >= 1.0:
            self.done = True

        return self._get_obs(), reward, self.done, {"task": self.task_id}

    def close(self):
        pass
