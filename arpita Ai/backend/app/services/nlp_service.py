"""
NLP and Conversation Pipeline Service.
Handles intent detection, sliding-window conversation memory, and prompt conditioning.
"""

import re
from typing import List, Dict, Any, Optional, Tuple
from ..models.chat_models import IntentType
from ..utils.logger import get_logger

logger = get_logger("nlp_service")


class NLPService:
    """
    NLP service providing intent classification, memory management, and prompt engineering.
    """

    # Keyword patterns for intent classification
    INTENT_PATTERNS = [
        (
            IntentType.CODE_DEBUG,
            re.compile(
                r"\b(debug|fix this|error|traceback|exception|bug|broken|doesn't work|syntaxerror|typeerror|nullpointer)\b",
                re.IGNORECASE
            )
        ),
        (
            IntentType.CODE_GENERATION,
            re.compile(
                r"\b(code|write a (function|script|class|component|program|api)|implement|python|javascript|typescript|html|css|sql|rust|go|c\+\+|java|react|flask)\b",
                re.IGNORECASE
            )
        ),
        (
            IntentType.EXPLANATION,
            re.compile(
                r"\b(explain|how does|what is|why does|difference between|how to|can you describe|walk me through)\b",
                re.IGNORECASE
            )
        ),
        (
            IntentType.CREATIVE,
            re.compile(
                r"\b(generate ideas|brainstorm|story|write a poem|creative|slogan|marketing|pitch|tagline)\b",
                re.IGNORECASE
            )
        ),
        (
            IntentType.REASONING,
            re.compile(
                r"\b(calculate|solve|derive|complexity|big o|optimize|algorithm|math|proof|logic)\b",
                re.IGNORECASE
            )
        ),
        (
            IntentType.CASUAL,
            re.compile(
                r"^(hi|hello|hey|greetings|good (morning|afternoon|evening)|how are you|who are you|thanks|thank you)[\.\?!]?$",
                re.IGNORECASE
            )
        ),
    ]

    def __init__(self, max_context_messages: int = 12):
        self.max_context_messages = max_context_messages

    def detect_intent(self, prompt: str) -> IntentType:
        """
        Classifies the user prompt into a high-level intent category.
        """
        if not prompt or not prompt.strip():
            return IntentType.GENERAL

        clean_text = prompt.strip()

        for intent, pattern in self.INTENT_PATTERNS:
            if pattern.search(clean_text):
                logger.debug(f"Detected intent '{intent.value}' for prompt: '{clean_text[:40]}...'")
                return intent

        return IntentType.GENERAL

    def optimize_context_memory(
        self,
        history: Optional[List[Dict[str, str]]],
        max_messages: Optional[int] = None
    ) -> List[Dict[str, str]]:
        """
        Trims and validates conversation history to fit within context budget.
        Enforces strict Gemini role alternation (user -> model -> user -> model),
        ensures the sequence starts with a 'user' turn, and collapses consecutive
        turns from the same role.
        """
        if not history or not isinstance(history, list):
            return []

        limit = max_messages if max_messages is not None else self.max_context_messages

        # 1. Filter and normalize items
        normalized: List[Dict[str, str]] = []
        for msg in history:
            if not isinstance(msg, dict):
                continue
            role = str(msg.get("role", "user")).strip().lower()
            text = str(msg.get("text") or msg.get("content") or "").strip()
            if not text:
                continue

            canonical_role = "model" if role in ("assistant", "model") else "user"
            
            # Collapse consecutive identical roles by appending text
            if normalized and normalized[-1]["role"] == canonical_role:
                normalized[-1]["text"] += f"\n\n{text}"
            else:
                normalized.append({
                    "role": canonical_role,
                    "text": text
                })

        # 2. Ensure history starts with a 'user' turn
        while normalized and normalized[0]["role"] != "user":
            normalized.pop(0)

        # 3. Ensure history ends with a 'model' turn (since current prompt is a 'user' turn)
        while normalized and normalized[-1]["role"] != "model":
            normalized.pop()

        # 4. Trim to most recent `limit` messages (must be even length for full turn pairs)
        if len(normalized) > limit:
            normalized = normalized[-limit:]
            # Re-verify that after trimming, first turn is still 'user'
            while normalized and normalized[0]["role"] != "user":
                normalized.pop(0)

        return normalized

    def construct_system_instruction(
        self,
        base_instruction: Optional[str] = None,
        intent: Optional[IntentType] = None
    ) -> str:
        """
        Builds the active system prompt by augmenting base persona with intent-specific formatting rules.
        """
        default_persona = (
            "You are Zeno AI, an intelligent, modern, versatile, and friendly AI assistant powered by Google Gemini. "
            "You deliver structured, accurate, articulate, and insightful responses. "
            "Always use clean markdown formatting with headings, bullet points, and code fences where relevant."
        )

        active_base = (base_instruction or "").strip() or default_persona

        # Tailor formatting instructions based on detected intent
        intent_enhancements = {
            IntentType.CODE_GENERATION: (
                "\n\nFormatting Guideline: The user is requesting code. "
                "Provide clean, well-commented, production-ready code blocks with the exact language identifier in backticks. "
                "Briefly explain key decisions."
            ),
            IntentType.CODE_DEBUG: (
                "\n\nFormatting Guideline: The user is debugging code. "
                "Identify the root cause clearly, provide the corrected code block with language tags, and summarize the fix."
            ),
            IntentType.EXPLANATION: (
                "\n\nFormatting Guideline: The user wants an explanation. "
                "Structure your answer with clear conceptual breakdowns, practical real-world analogies, and takeaways."
            ),
            IntentType.CREATIVE: (
                "\n\nFormatting Guideline: Engage your creativity with vivid, high-impact ideas, compelling copy, and structured options."
            ),
            IntentType.REASONING: (
                "\n\nFormatting Guideline: Provide rigorous step-by-step reasoning, mathematical clarity, or complexity analysis."
            ),
            IntentType.CASUAL: (
                "\n\nFormatting Guideline: Be warm, engaging, concise, and helpful."
            ),
            IntentType.GENERAL: ""
        }

        extra_guide = intent_enhancements.get(intent or IntentType.GENERAL, "")
        return active_base + extra_guide


# Singleton instance
nlp_service = NLPService()
