# app/ai/routes.py
from flask import render_template, request, jsonify, current_app, flash
from flask_login import current_user, login_required
from app.ai import ai
from app.decorators import role_required
from app.ai import service


@ai.route('/manager/assistant')
@login_required
@role_required('manager')
def assistant():
    return render_template('manager/assistant.html')


@ai.route('/manager/assistant/preview', methods=['POST'])
@login_required
@role_required('manager')
def preview():
    text = (request.json or {}).get('text', '').strip()
    if not text or len(text) > 500:
        return jsonify(error="Enter a request under 500 characters."), 400
    try:
        return jsonify(service.preview(text))
    except Exception:
        current_app.logger.exception("AI assistant preview failed")
        return jsonify(error="The assistant is unavailable right now. Use the manual shift form."), 503


@ai.route('/manager/assistant/apply', methods=['POST'])
@login_required
@role_required('manager')
def apply():
    actions = (request.json or {}).get('actions', [])
    applied, skipped = service.apply_actions(actions, current_user)
    return jsonify(applied=applied, skipped=skipped)