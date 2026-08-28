"""
Request payload validation utilities for Zeno AI API.
"""

from typing import Dict, Any, Tuple, Optional, List
from .error_handlers import ValidationError


def validate_chat_payload(
    data: Any,
    max_message_length: int = 10000
) -> Dict[str, Any]:
    """
    Validates and sanitizes the JSON body of a /api/chat request.

    Returns:
        dict: Sanitized payload with validated 'message', 'history', 'system_instruction', etc.
        
    Raises:
        ValidationError: If any validation rule is violated.
    """
    if data is None:
        raise ValidationError("Request body cannot be empty. Expected JSON payload.")

    if not isinstance(data, dict):
        raise ValidationError("Invalid request body. Expected a JSON object.")

    # 1. Validate 'message'
    if "message" not in data:
        raise ValidationError("Missing required field 'message' in request body.")

    message = data.get("message")
    if not isinstance(message, str):
        raise ValidationError("Field 'message' must be a string.")

    cleaned_message = message.strip()
    if not cleaned_message:
        raise ValidationError("Message cannot be empty. Please provide a prompt.")

    if len(cleaned_message) > max_message_length:
        raise ValidationError(
            f"Message length ({len(cleaned_message)} chars) exceeds maximum allowed limit of {max_message_length} characters."
        )

    # 2. Validate optional 'history'
    raw_history = data.get("history")
    sanitized_history: Optional[List[Dict[str, str]]] = None

    if raw_history is not None:
        if not isinstance(raw_history, list):
            raise ValidationError("Field 'history' must be an array of message objects.")

        sanitized_history = []
        for idx, item in enumerate(raw_history):
            if not isinstance(item, dict):
                continue

            role = str(item.get("role", "")).strip().lower()
            text = str(item.get("text") or item.get("content") or "").strip()

            if role not in ("user", "assistant", "model"):
                role = "user"

            if text:
                sanitized_history.append({
                    "role": "model" if role in ("assistant", "model") else "user",
                    "text": text
                })

    # 3. Validate optional 'system_instruction'
    system_instruction = data.get("system_instruction")
    if system_instruction is not None and not isinstance(system_instruction, str):
        system_instruction = None

    # 4. Optional model override
    model_override = data.get("model")
    if model_override and isinstance(model_override, str):
        model_override = model_override.strip()
    else:
        model_override = None

    return {
        "message": cleaned_message,
        "history": sanitized_history or [],
        "system_instruction": system_instruction.strip() if system_instruction else None,
        "model": model_override
    }
