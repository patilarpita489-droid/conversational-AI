"""
Chat API Routes Blueprint.
Handles POST /api/chat with validation, intent detection, memory optimization, and LLM generation.
"""

from flask import Blueprint, request, jsonify
from ..services.gemini_service import gemini_service
from ..services.nlp_service import nlp_service
from ..utils.validators import validate_chat_payload
from ..utils.logger import get_logger

logger = get_logger("chat_routes")
chat_bp = Blueprint("chat", __name__, url_prefix="/api")


@chat_bp.route("/chat", methods=["POST"])
def handle_chat():
    """
    Main chat endpoint.
    
    Request JSON:
        {
            "message": "Hello Zeno",
            "history": [{"role": "user", "text": "..."}, {"role": "model", "text": "..."}],
            "system_instruction": "optional custom persona",
            "model": "optional model override"
        }
        
    Response JSON:
        {
            "response": "Hello! How can I assist you today?",
            "model": "gemini-3.5-flash",
            "intent": "casual",
            "usage": {...}
        }
    """
    if not request.is_json:
        return jsonify({
            "error": "Invalid Content-Type. Request must be 'application/json'.",
            "status_code": 400
        }), 400

    raw_data = request.get_json(silent=True)
    
    # 1. Validate payload
    payload = validate_chat_payload(raw_data)
    user_message = payload["message"]
    history = payload["history"]
    base_system_instruction = payload["system_instruction"]
    preferred_model = payload["model"]

    # 2. Intent Detection
    intent = nlp_service.detect_intent(user_message)

    # 3. Optimize Conversation Memory
    optimized_history = nlp_service.optimize_context_memory(history)

    # 4. Construct Augmented System Instruction
    active_system_instruction = nlp_service.construct_system_instruction(
        base_instruction=base_system_instruction,
        intent=intent
    )

    logger.info(
        f"Processing chat request | Intent: {intent.value} | "
        f"Msg Length: {len(user_message)} chars | Context Turns: {len(optimized_history)}"
    )

    # 5. Generate LLM response via Gemini Service
    result = gemini_service.generate_response(
        message=user_message,
        conversation_history=optimized_history,
        system_instruction=active_system_instruction,
        preferred_model=preferred_model
    )

    # 6. Handle errors
    if "error" in result:
        status_code = result.get("status_code", 500)
        logger.warning(f"Generation error [HTTP {status_code}]: {result['error']}")
        return jsonify({
            "error": result["error"],
            "status_code": status_code
        }), status_code

    # 7. Return structured success response
    return jsonify({
        "response": result["response"],
        "model": result.get("model", gemini_service.primary_model),
        "intent": intent.value,
        "usage": result.get("usage")
    }), 200
