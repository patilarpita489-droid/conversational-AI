"""
Gemini Service Module for Zeno AI Assistant.
Provides enterprise-grade integration with Google Gemini 3.5 Flash and resilient fallback models.
Supports both `google-genai` and `google-generativeai` SDKs.
"""

import os
from typing import Optional, Dict, Any, List, Tuple
from ..config import get_config
from ..utils.logger import get_logger

logger = get_logger("gemini_service")


class GeminiService:
    """
    Service to interact with Google Gemini models with automatic fallback, token management,
    and structured error recovery.
    """

    def __init__(self, config=None):
        self.config = config or get_config()
        self.api_key = (self.config.GEMINI_API_KEY or "").strip().strip("\"'").strip()
        self.primary_model = self.config.GEMINI_MODEL
        self.fallback_models = list(self.config.FALLBACK_MODELS)
        
        self._genai_client = None
        self._sdk_type: Optional[str] = None
        self._initialize_sdk()

    def _initialize_sdk(self):
        """
        Initializes the Gemini client. Prioritizes `google-genai` modern SDK,
        with fallback to `google-generativeai`.
        """
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            logger.warning(
                "GEMINI_API_KEY is not configured or contains placeholder value. "
                "Please configure a valid GEMINI_API_KEY in your .env file."
            )
            return

        # 1. Try modern google-genai SDK
        try:
            from google import genai
            self._genai_client = genai.Client(api_key=self.api_key)
            self._sdk_type = "google-genai"
            logger.info("Initialized modern Google GenAI Client successfully.")
            return
        except ImportError:
            logger.debug("`google-genai` not installed. Attempting `google-generativeai` fallback.")
        except Exception as e:
            logger.warning(f"Error initializing `google-genai` client: {e}")

        # 2. Try legacy google-generativeai SDK
        try:
            import google.generativeai as legacy_genai
            legacy_genai.configure(api_key=self.api_key)
            self._genai_client = legacy_genai
            self._sdk_type = "google-generativeai"
            logger.info("Initialized `google.generativeai` fallback client successfully.")
            return
        except ImportError:
            logger.error("Neither `google-genai` nor `google-generativeai` is installed.")
            self._sdk_type = None
        except Exception as e:
            logger.error(f"Error initializing `google-generativeai` client: {e}")
            self._sdk_type = None

    def refresh_credentials(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Refreshes API key and active model configuration dynamically.
        """
        if api_key:
            self.api_key = api_key.strip().strip("\"'").strip()
        else:
            self.api_key = os.getenv("GEMINI_API_KEY", "").strip().strip("\"'").strip()

        if model:
            self.primary_model = model.strip().strip("\"'").strip()
        else:
            self.primary_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash").strip().strip("\"'").strip() or "gemini-3.5-flash"

        self._initialize_sdk()

    def get_status(self) -> Dict[str, Any]:
        """
        Returns the current operational status of the Gemini service.
        """
        is_configured = bool(
            self.api_key and 
            self.api_key != "your_gemini_api_key_here" and
            len(self.api_key) > 10
        )
        return {
            "configured": is_configured,
            "primary_model": self.primary_model,
            "fallback_models": self.fallback_models,
            "sdk": self._sdk_type or "None (Requires google-genai or google-generativeai)",
            "api_key_set": is_configured,
            "max_output_tokens": self.config.MAX_OUTPUT_TOKENS,
            "temperature": self.config.TEMPERATURE
        }

    def _get_candidate_models(self, preferred_model: Optional[str] = None) -> List[str]:
        """
        Builds an ordered list of candidate models to try for generation.
        """
        candidates = []
        if preferred_model and preferred_model.strip():
            m = preferred_model.strip().strip("\"'").strip()
            if m:
                candidates.append(m)
        
        if self.primary_model not in candidates:
            candidates.append(self.primary_model)
            
        for fallback in self.fallback_models:
            if fallback and fallback not in candidates:
                candidates.append(fallback)
                
        return candidates

    def generate_response(
        self,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        system_instruction: Optional[str] = None,
        preferred_model: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Sends prompt to Gemini API with automatic candidate model fallback.
        
        Returns:
            dict: {"response": text, "model": used_model, "usage": ...}
                  or {"error": error_message, "status_code": int}
        """
        # Re-check credentials
        if not self._genai_client or not self.api_key:
            self.refresh_credentials()

        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            return {
                "error": "Gemini API key is not configured. Please add your GEMINI_API_KEY in the `.env` file and restart the server.",
                "status_code": 401
            }

        if not self._sdk_type:
            return {
                "error": "Gemini SDK is not installed on the server. Please run: pip install -r backend/requirements.txt",
                "status_code": 500
            }

        candidate_models = self._get_candidate_models(preferred_model)
        last_error = None
        last_status_code = 500

        for model_name in candidate_models:
            logger.info(f"Attempting response generation using model: '{model_name}'")
            try:
                if self._sdk_type == "google-genai":
                    result = self._generate_with_genai(
                        model_name=model_name,
                        message=message,
                        conversation_history=conversation_history,
                        system_instruction=system_instruction
                    )
                else:
                    result = self._generate_with_legacy(
                        model_name=model_name,
                        message=message,
                        conversation_history=conversation_history,
                        system_instruction=system_instruction
                    )

                # If successful, return immediately
                logger.info(f"Successfully generated response using model: '{model_name}'")
                return result

            except Exception as exc:
                err_str = str(exc)
                logger.warning(f"Generation failed with model '{model_name}': {err_str}")
                last_error, last_status_code = self._classify_error(err_str, model_name)

                # If the error was NOT_FOUND / 404 / 400 with model invalidation, try fallback candidate
                if "NOT_FOUND" in err_str or "not found" in err_str.lower() or "404" in err_str or "is not supported" in err_str.lower():
                    logger.info(f"Model '{model_name}' unavailable. Trying next candidate model in fallback chain...")
                    continue
                # If invalid key or authentication error, stop fallback
                elif last_status_code == 401:
                    break
                # If rate limited (429), try fallback model
                elif last_status_code == 429:
                    logger.info(f"Quota / rate limit with '{model_name}'. Trying next candidate model...")
                    continue
                else:
                    # Other unknown or temporary error, attempt one fallback candidate
                    continue

        # If all candidate models failed
        return {
            "error": last_error or "All candidate Gemini models failed to respond.",
            "status_code": last_status_code
        }

    def _generate_with_genai(
        self,
        model_name: str,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]],
        system_instruction: Optional[str]
    ) -> Dict[str, Any]:
        """
        Executes generation using the modern `google-genai` SDK.
        """
        from google.genai import types

        config = types.GenerateContentConfig(
            system_instruction=system_instruction.strip() if system_instruction else None,
            temperature=self.config.TEMPERATURE,
            top_p=self.config.TOP_P,
            top_k=self.config.TOP_K,
            max_output_tokens=self.config.MAX_OUTPUT_TOKENS
        )

        contents = []
        if conversation_history:
            for item in conversation_history:
                role = "user" if item.get("role") == "user" else "model"
                text = item.get("text", "").strip()
                if text:
                    contents.append(
                        types.Content(
                            role=role,
                            parts=[types.Part.from_text(text=text)]
                        )
                    )

        # Current user turn
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=message.strip())]
            )
        )

        response = self._genai_client.models.generate_content(
            model=model_name,
            contents=contents,
            config=config
        )

        response_text = ""
        if hasattr(response, "text") and response.text:
            response_text = response.text
        elif hasattr(response, "candidates") and response.candidates:
            candidate = response.candidates[0]
            if hasattr(candidate, "content") and hasattr(candidate.content, "parts"):
                parts = candidate.content.parts
                response_text = "".join([getattr(p, "text", "") for p in parts if getattr(p, "text", None)])

        if not response_text:
            raise ValueError("No text was returned by the model. The prompt may have triggered content safety filters.")

        usage_info = None
        if hasattr(response, "usage_metadata") and response.usage_metadata:
            u = response.usage_metadata
            usage_info = {
                "prompt_tokens": getattr(u, "prompt_token_count", None),
                "candidates_tokens": getattr(u, "candidates_token_count", None),
                "total_tokens": getattr(u, "total_token_count", None)
            }

        return {
            "response": response_text.strip(),
            "model": model_name,
            "usage": usage_info
        }

    def _generate_with_legacy(
        self,
        model_name: str,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]],
        system_instruction: Optional[str]
    ) -> Dict[str, Any]:
        """
        Executes generation using legacy `google-generativeai` SDK.
        """
        legacy_genai = self._genai_client

        gen_config = {
            "temperature": self.config.TEMPERATURE,
            "top_p": self.config.TOP_P,
            "top_k": self.config.TOP_K,
            "max_output_tokens": self.config.MAX_OUTPUT_TOKENS
        }

        model = legacy_genai.GenerativeModel(
            model_name=model_name,
            system_instruction=system_instruction.strip() if system_instruction else None,
            generation_config=gen_config
        )

        if conversation_history:
            formatted_history = []
            for item in conversation_history:
                role = "user" if item.get("role") == "user" else "model"
                text = item.get("text", "").strip()
                if text:
                    formatted_history.append({"role": role, "parts": [text]})
            if formatted_history:
                chat = model.start_chat(history=formatted_history)
                response = chat.send_message(message.strip())
            else:
                response = model.generate_content(message.strip())
        else:
            response = model.generate_content(message.strip())

        response_text = ""
        if hasattr(response, "text") and response.text:
            response_text = response.text
        elif hasattr(response, "candidates") and response.candidates:
            candidate = response.candidates[0]
            if hasattr(candidate, "content") and hasattr(candidate.content, "parts"):
                parts = candidate.content.parts
                response_text = "".join([getattr(p, "text", "") for p in parts if getattr(p, "text", None)])

        if response_text and response_text.strip():
            return {
                "response": response_text.strip(),
                "model": model_name
            }
        else:
            raise ValueError("No text returned by legacy Gemini SDK. The prompt may have triggered content safety filters.")

    def _classify_error(self, error_str: str, model_name: str) -> Tuple[str, int]:
        """
        Translates raw Gemini exception strings into user-friendly messages and HTTP status codes.
        """
        lower = error_str.lower()
        if "api_key_invalid" in lower or "api key not valid" in lower or "invalid api key" in lower or "unauthenticated" in lower:
            return (
                "Invalid Google Gemini API Key. Please verify your GEMINI_API_KEY in the `.env` file.",
                401
            )
        elif "permission_denied" in lower or "403" in lower:
            return (
                "Access denied for Gemini API key. Please check your API key permissions at Google AI Studio.",
                403
            )
        elif "resource_exhausted" in lower or "quota" in lower or "429" in lower or "rate limit" in lower:
            return (
                f"Gemini API quota exceeded or rate limit reached on model '{model_name}'. Please wait a moment.",
                429
            )
        elif "not_found" in lower or "models/" in lower or "404" in lower or "is not supported" in lower:
            return (
                f"The requested Gemini model '{model_name}' was not found or is unavailable.",
                404
            )
        elif "blocked" in lower or "safety" in lower or "finish_reason: safety" in lower:
            return (
                "The response was blocked by Gemini safety filters.",
                400
            )
        else:
            return (
                f"Gemini API error: {error_str}",
                500
            )


# Global singleton instance
gemini_service = GeminiService()
