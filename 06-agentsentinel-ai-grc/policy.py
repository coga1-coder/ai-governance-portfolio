"""Offline, single-process authorization reference. No external tools are invoked."""
from dataclasses import dataclass
from threading import Lock
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
INVENTORY = {a["id"]: a for a in json.loads((BASE/"agent_inventory.json").read_text())}
FORBIDDEN = frozenset({"actuate_ot", "decide_hiring", "export_pii", "change_iam", "delete_logs"})
GATED = frozenset({"submit_ticket"})

@dataclass(frozen=True)
class Request:
    request_id: str
    principal: str
    agent: str
    tool: str
    resource: str

@dataclass(frozen=True)
class Context:
    # Trusted server-side identity and state, never accepted from model output.
    principal: str
    authenticated: bool = True
    suspended: bool = False
    mode: str = "ENFORCE"

@dataclass(frozen=True)
class Approval:
    request: Request
    approver: str
    issued_at: int
    expires_at: int

class Policy:
    def __init__(self):
        self._approvals = {}
        self._used = set()
        self._lock = Lock()
        # Fixture only: production must use verified identity provider and owner assignments.
        self._approvers = {"service": {"it-supervisor"}}

    def approve(self, request, approver, now, ttl=60):
        """Trusted approval service only. Reject self-approval, replay and overscoped grants."""
        if (not self._valid(request) or request.tool not in GATED
            or request.resource not in INVENTORY.get(request.agent, {}).get("scope", {}).get(request.tool, [])
            or approver == request.principal
            or approver not in self._approvers.get(request.agent, set())
            or not isinstance(now, int) or not isinstance(ttl, int)
            or not 0 < ttl <= 300):
            return False
        with self._lock:
            if request.request_id in self._used or request.request_id in self._approvals:
                return False
            self._approvals[request.request_id] = Approval(request, approver, now, now+ttl)
        return True

    @staticmethod
    def _valid(req):
        return isinstance(req, Request) and all(
            isinstance(s, str) and bool(s.strip()) and len(s) <= 128 and "*" not in s
            for s in (req.request_id, req.principal, req.agent, req.tool, req.resource)
        )

    def decide(self, req, ctx, now):
        if not self._valid(req) or not isinstance(ctx, Context) or not isinstance(now, int):
            return False, "invalid_request"
        if ctx.mode != "ENFORCE":
            return False, "enforcement_required"
        if ctx.authenticated is not True or ctx.suspended is not False:
            return False, "identity_unavailable"
        if ctx.principal != req.principal or ctx.principal != "svc:"+req.agent:
            return False, "identity_mismatch"
        if req.tool in FORBIDDEN:
            return False, "explicit_deny"
        if req.resource not in INVENTORY.get(req.agent, {}).get("scope", {}).get(req.tool, []):
            return False, "default_deny"
        if req.tool in GATED:
            with self._lock:
                if req.request_id in self._used:
                    return False, "approval_replay"
                grant = self._approvals.get(req.request_id)
                if not grant or grant.request != req or not grant.issued_at <= now < grant.expires_at:
                    return False, "approval_required"
                self._used.add(req.request_id)
                del self._approvals[req.request_id]
            return True, "approved_once"
        return True, "scoped_allow"
