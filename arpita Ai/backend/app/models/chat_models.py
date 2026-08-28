"""
Data classes and schema definitions for chat messages, intents, and responses.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
from enum import Enum


class IntentType(str, Enum):
    """Detected user intent categories."""
    CODE_GENERATION = "code_generation"
    CODE_DEBUG = "code_debug"
    EXPLANATION = "explanation"
    CREATIVE = "creative"
    REASONING = "reasoning"
    CASUAL = "casual"
    GENERAL = "general"


@dataclass
class ChatMessage:
    """Individual chat turn."""
    role: str  # 'user' or 'model' / 'assistant'
    text: str
    timestamp: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ChatRequest:
    """Structured representation of incoming chat payload."""
    message: str
    history: List[ChatMessage] = field(default_factory=list)
    system_instruction: Optional[str] = None
    model: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ChatResponse:
    """Structured representation of outgoing chat response."""
    response: str
    model: str
    intent: Optional[str] = None
    usage: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        res: Dict[str, Any] = {
            "response": self.response,
            "model": self.model
        }
        if self.intent:
            res["intent"] = self.intent
        if self.usage:
            res["usage"] = self.usage
        return res


@dataclass
class HealthResponse:
    """Health check endpoint response payload."""
    status: str
    service: str
    version: str
    primary_model: str
    fallback_models: List[str]
    sdk: str
    api_key_configured: bool

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
