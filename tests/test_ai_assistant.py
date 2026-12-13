# tests/test_ai_assistant.py
from types import SimpleNamespace
from datetime import date, time
from app.ai import service
from app.models import Shift


def fake_client(*calls):
    """calls: (tool_name, input_dict) pairs."""
    blocks = [SimpleNamespace(type="tool_use", name=n, input=i) for n, i in calls]
    resp = SimpleNamespace(content=blocks)
    return SimpleNamespace(messages=SimpleNamespace(create=lambda **kw: resp))


def test_preview_flags_conflict(app, db, roles, make_user):
    # Arrange: employee with an existing 06:00-14:00 shift, plus a route.
    # (Use your make_user fixture and create a Route and Shift as in test_shift_conflicts.py)
    ...
    # Act: client proposes an overlapping shift -> expect item ok == False
    ...


def test_apply_revalidates(app, db, roles, make_user):
    # Send a create_shift action with a nonexistent user_id
    # -> apply_actions returns applied == 0 and one skipped entry.
    ...


def test_clarification_passthrough(app, db):
    client = fake_client(("ask_clarification", {"question": "Which Jake?"}))
    result = service.preview("put jake on tuesday", client=client)
    assert result["clarification"] == "Which Jake?"
    assert result["items"] == []