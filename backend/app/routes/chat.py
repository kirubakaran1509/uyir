import re
from flask import Blueprint, request, jsonify, g
import json
from app import db
from app.models.db_models import Conversation, ChatMessage
from app.services.retrieval_service import retrieve, is_relevant
from app.services.safety_service import is_unsafe_query, append_disclaimer
from app.services.llm_service import generate_response
from app.utils.auth_decorator import require_auth

chat_bp = Blueprint('chat', __name__)

STOPWORDS = {"what", "are", "is", "the", "a", "an", "of", "for", "about", "it",
             "do", "does", "can", "how", "why", "when", "where", "to", "and",
             "or", "in", "on", "with", "that", "this", "i", "you", "my"}


def _keywords(text):
    words = re.findall(r"[a-zA-Z]+", text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 2]


def _load_history(conversation_id, limit=6):
    if not conversation_id:
        return []
    msgs = (ChatMessage.query
            .filter_by(conversation_id=conversation_id)
            .order_by(ChatMessage.seq.desc())
            .limit(limit)
            .all())
    msgs.reverse()
    return [{"role": m.role, "content": m.content} for m in msgs]


def _build_search_query(query, history):
    if not history:
        return query
    last_user_turns = [h["content"] for h in history if h["role"] == "user"]
    if not last_user_turns:
        return query
    prior_keywords = _keywords(last_user_turns[-1])
    new_keywords = set(_keywords(query))
    carry_over = [w for w in prior_keywords if w not in new_keywords]
    if not carry_over:
        return query
    return f"{query} {' '.join(carry_over)}"


@chat_bp.route('/message', methods=['POST'])
@require_auth
def send_message():
    data = request.get_json()
    query = (data.get('message') or '').strip()
    conversation_id = data.get('conversation_id')

    if not query:
        return jsonify({'error': 'message is required'}), 400

    if conversation_id:
        conv = Conversation.query.filter_by(id=conversation_id).first()
        if not conv or conv.user_id != g.user_id:
            return jsonify({'error': 'conversation not found'}), 404

    if is_unsafe_query(query):
        answer = (
            "I can't provide dosage or prescription guidance. "
            "Please consult a licensed healthcare professional for that."
        )
        sources = []
    else:
        history = _load_history(conversation_id)
        search_query = _build_search_query(query, history)
        results = retrieve(search_query)
        if not is_relevant(results):
            answer = 'I do not have reliable information on that topic in my knowledge base.'
            sources = []
        else:
            try:
                answer = generate_response(query, results, history=history)
            except RuntimeError as e:
                return jsonify({'error': str(e)}), 503
            answer = append_disclaimer(answer)
            sources = [{'source': r['source'], 'similarity': r['similarity']} for r in results]

    if conversation_id:
        db.session.add(ChatMessage(conversation_id=conversation_id, role='user', content=query))
        db.session.add(ChatMessage(conversation_id=conversation_id, role='assistant',
                                    content=answer, sources=json.dumps(sources)))
        db.session.commit()

    return jsonify({'response': answer, 'sources': sources})


@chat_bp.route('/conversations/<conversation_id>/messages', methods=['GET'])
@require_auth
def get_messages(conversation_id):
    conv = Conversation.query.filter_by(id=conversation_id).first()
    if not conv or conv.user_id != g.user_id:
        return jsonify({'error': 'conversation not found'}), 404

    msgs = (ChatMessage.query
            .filter_by(conversation_id=conversation_id)
            .order_by(ChatMessage.seq.asc())
            .all())
    return jsonify([
        {'role': m.role, 'content': m.content,
         'sources': json.loads(m.sources) if m.sources else [],
         'created_at': m.created_at.isoformat()}
        for m in msgs
    ])


@chat_bp.route('/conversations/<user_id>', methods=['GET'])
@require_auth
def get_conversations(user_id):
    if user_id != g.user_id:
        return jsonify({'error': 'forbidden'}), 403
    conversations = Conversation.query.filter_by(user_id=user_id).all()
    return jsonify([{'id': c.id, 'title': c.title, 'created_at': c.created_at.isoformat()}
                     for c in conversations])


@chat_bp.route('/conversations', methods=['POST'])
@require_auth
def create_conversation():
    data = request.get_json() or {}
    conv = Conversation(user_id=g.user_id, title=data.get('title', 'New Conversation'))
    db.session.add(conv)
    db.session.commit()
    return jsonify({'id': conv.id, 'title': conv.title})
