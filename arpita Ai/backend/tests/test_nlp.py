"""
Unit tests for NLPService (Intent classification, context memory sliding window, system prompts).
"""

import unittest
from app.services.nlp_service import NLPService
from app.models.chat_models import IntentType


class TestNLPService(unittest.TestCase):
    """Test NLP Intent Detection and Conversation Management."""

    def setUp(self):
        self.nlp = NLPService(max_context_messages=4)

    def test_detect_intent_code_generation(self):
        prompts = [
            "Write a python script to parse CSV files",
            "Can you code a javascript debounce function?",
            "Implement a binary search algorithm in C++",
            "Create a React component for a dropdown navbar"
        ]
        for prompt in prompts:
            intent = self.nlp.detect_intent(prompt)
            self.assertEqual(intent, IntentType.CODE_GENERATION, f"Failed for: {prompt}")

    def test_detect_intent_code_debug(self):
        prompts = [
            "Fix this bug in my python code",
            "I am getting a TypeError: NoneType object is not subscriptable",
            "Debug why this function doesn't work",
            "Here is the traceback exception error"
        ]
        for prompt in prompts:
            intent = self.nlp.detect_intent(prompt)
            self.assertEqual(intent, IntentType.CODE_DEBUG, f"Failed for: {prompt}")

    def test_detect_intent_explanation(self):
        prompts = [
            "Explain how WebSockets work",
            "What is the difference between TCP and UDP?",
            "Why does JavaScript use an event loop?",
            "Can you walk me through quantum computing?"
        ]
        for prompt in prompts:
            intent = self.nlp.detect_intent(prompt)
            self.assertEqual(intent, IntentType.EXPLANATION, f"Failed for: {prompt}")

    def test_detect_intent_casual(self):
        prompts = ["Hello", "Hi", "Hey", "good morning", "thanks!"]
        for prompt in prompts:
            intent = self.nlp.detect_intent(prompt)
            self.assertEqual(intent, IntentType.CASUAL, f"Failed for: {prompt}")

    def test_detect_intent_creative(self):
        prompts = ["Generate ideas for a coffee shop slogan", "Brainstorm startup concepts", "Write a poem about nature"]
        for prompt in prompts:
            intent = self.nlp.detect_intent(prompt)
            self.assertEqual(intent, IntentType.CREATIVE, f"Failed for: {prompt}")

    def test_detect_intent_reasoning(self):
        prompts = ["Calculate the derivative of x^3", "Solve this logic puzzle", "Optimize the Big O complexity of this algorithm"]
        for prompt in prompts:
            intent = self.nlp.detect_intent(prompt)
            self.assertEqual(intent, IntentType.REASONING, f"Failed for: {prompt}")

    def test_context_memory_sliding_window(self):
        history = [
            {"role": "user", "text": "Msg 1"},
            {"role": "assistant", "text": "Msg 2"},
            {"role": "user", "text": "Msg 3"},
            {"role": "assistant", "text": "Msg 4"},
            {"role": "user", "text": "Msg 5"},
            {"role": "assistant", "text": "Msg 6"},
        ]
        trimmed = self.nlp.optimize_context_memory(history, max_messages=4)
        self.assertEqual(len(trimmed), 4)
        self.assertEqual(trimmed[0]["text"], "Msg 3")
        self.assertEqual(trimmed[-1]["text"], "Msg 6")

    def test_context_memory_role_alternation_and_start_user(self):
        # Case where history starts with model turn
        history = [
            {"role": "model", "text": "Stray initial bot message"},
            {"role": "user", "text": "User question"},
            {"role": "model", "text": "Model answer"},
            {"role": "user", "text": "Trailing user turn without model response"}
        ]
        optimized = self.nlp.optimize_context_memory(history)
        self.assertEqual(len(optimized), 2)
        self.assertEqual(optimized[0]["role"], "user")
        self.assertEqual(optimized[0]["text"], "User question")
        self.assertEqual(optimized[1]["role"], "model")
        self.assertEqual(optimized[1]["text"], "Model answer")

    def test_context_memory_collapse_consecutive_same_role(self):
        history = [
            {"role": "user", "text": "Part 1"},
            {"role": "user", "text": "Part 2"},
            {"role": "model", "text": "Response 1"},
            {"role": "model", "text": "Response 2"}
        ]
        optimized = self.nlp.optimize_context_memory(history)
        self.assertEqual(len(optimized), 2)
        self.assertEqual(optimized[0]["role"], "user")
        self.assertIn("Part 1", optimized[0]["text"])
        self.assertIn("Part 2", optimized[0]["text"])
        self.assertEqual(optimized[1]["role"], "model")
        self.assertIn("Response 1", optimized[1]["text"])
        self.assertIn("Response 2", optimized[1]["text"])

    def test_system_instruction_augmentation(self):
        prompt = self.nlp.construct_system_instruction(
            base_instruction="You are a helpful assistant.",
            intent=IntentType.CODE_GENERATION
        )
        self.assertIn("You are a helpful assistant.", prompt)
        self.assertIn("Formatting Guideline", prompt)
        self.assertIn("code blocks", prompt)


if __name__ == "__main__":
    unittest.main()
