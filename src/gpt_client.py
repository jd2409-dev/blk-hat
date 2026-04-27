import os
from gpt4all import GPT4All
import logging

class GPTClient:
    def __init__(self, model_name=None):
        self.model_name = model_name
        self.model = None
        self.logger = logging.getLogger("GPTClient")

    def find_local_model(self):
        """Attempts to find a locally installed .gguf model in common directories."""
        from pathlib import Path
        search_paths = [
            Path.home() / "AppData/Local/nomic.ai/GPT4All",
            Path.home() / ".cache/gpt4all",
        ]
        
        for path in search_paths:
            if path.exists():
                models = list(path.glob("*.gguf"))
                if models:
                    # Prefer Llama-3 or large models if multiple exist
                    for m in models:
                        if "Llama-3" in m.name:
                            return str(m)
                    return str(models[0])
        return None

    def load_model(self):
        if not self.model_name:
            local_model = self.find_local_model()
            if local_model:
                self.model_name = local_model
                self.logger.info(f"Auto-detected local model: {self.model_name}")
            else:
                self.model_name = "Meta-Llama-3-8B-Instruct.Q4_0.gguf"
                self.logger.info(f"No local model found, defaulting to {self.model_name}")
        
        self.logger.info(f"Loading model {self.model_name}...")
        # If it's a full path, GPT4All might handle it differently, 
        # but usually it takes the name or path.
        self.model = GPT4All(self.model_name)
        self.logger.info("Model loaded successfully.")

    def generate_response(self, prompt, system_prompt=None):
        if not self.model:
            self.load_model()
        
        with self.model.chat_session(system_prompt):
            response = self.model.generate(prompt, max_tokens=1024)
            return response

if __name__ == "__main__":
    client = GPTClient()
    print(client.generate_response("Hello, who are you?"))
