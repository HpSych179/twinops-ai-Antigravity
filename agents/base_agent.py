import os
import datetime
from google import genai
from models.shared_state import DigitalTwinState

class BaseAgent:
    def __init__(self, name: str, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        self.name = name
        self.model_name = model_name
        self.client = None
        
        # Check API Key
        effective_key = api_key or os.environ.get("GEMINI_API_KEY")
        if effective_key:
            try:
                self.client = genai.Client(api_key=effective_key)
            except Exception as e:
                print(f"Error initializing Gemini Client in {self.name}: {e}")
                
    def log(self, state: DigitalTwinState, message: str):
        """Append an execution message to the shared Digital Twin logs."""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
        log_entry = {
            "agent": self.name,
            "timestamp": timestamp,
            "message": message
        }
        state.execution_logs.append(log_entry)
        print(f"[{timestamp}] {self.name}: {message}")
        
    def query_llm(self, prompt: str, system_instruction: str = None) -> str:
        """Helper to invoke Gemini model for generation, with fallback."""
        if not self.client:
            return "Error: Gemini API Client not initialized. Please verify your API key."
            
        try:
            # We can use the system_instruction directly in configuration
            from google.genai import types
            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.2,
            )
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config
            )
            return response.text
        except Exception as e:
            return f"Error during LLM generation in {self.name}: {str(e)}"
            
    def run(self, state: DigitalTwinState) -> DigitalTwinState:
        """Executes the agent's logic. Overridden by child classes."""
        raise NotImplementedError("Each agent must implement the run method")
