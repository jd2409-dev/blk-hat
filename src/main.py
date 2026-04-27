import sys
import os
import json
import time
from rich.live import Live
from ui import EnterpriseUI
from gpt_client import GPTClient
from hex_client import HexClient

class BlkHatApp:
    def __init__(self):
        self.ui = EnterpriseUI()
        self.gpt = GPTClient()
        self.hex = HexClient()
        self.tools_catalog = None

    def initialize(self):
        self.ui.update_header()
        self.ui.update_footer("Initializing HexStrike connection...")
        self.ui.add_hex_log("Connecting to NyxStrike server at http://localhost:8888")
        
        # Try to get tools
        for _ in range(5):
            self.tools_catalog = self.hex.get_tools()
            if self.tools_catalog:
                break
            self.ui.add_hex_log("Waiting for HexStrike server...")
            time.sleep(2)
        
        if not self.tools_catalog:
            self.ui.add_hex_log("[red]Error: Could not connect to HexStrike server.[/]")
            return False

        self.ui.add_hex_log(f"Successfully loaded {self.tools_catalog['total']} tools.")
        
        self.ui.update_footer("Loading GPT4All model...")
        self.ui.add_gpt_log("Loading local LLM model... please wait.")
        self.gpt.load_model()
        self.ui.add_gpt_log("Model loaded and ready.")
        
        self.ui.update_footer("System Ready.")
        return True

    def run(self):
        if not self.initialize():
            return

        # Start UI
        with Live(self.ui.render(), refresh_per_second=4, screen=True) as live:
            self.ui.add_gpt_log("Autonomous Pen-Tester Active. What is our target?")
            
            while True:
                self.ui.update_footer("Enter target/task or 'exit':")
                live.refresh()
                
                # Stop live to take input cleanly
                live.stop()
                try:
                    target = self.ui.console.input("[bold green]Operator[/]> ")
                finally:
                    live.start()
                
                if target.lower() == 'exit':
                    break
                
                self.ui.add_gpt_log(target, sender="Operator")
                self.process_task(target)

    def process_task(self, task):
        self.ui.update_footer(f"Processing task: {task}")
        
        # Prepare system prompt with tools info
        tools_summary = []
        for t in self.tools_catalog['tools'][:20]: # Limit for context
            tools_summary.append(f"- {t['name']}: {t['desc']} (Endpoint: {t['endpoint']})")
        
        system_prompt = f"""
You are an autonomous penetration testing agent. 
Available tools:
{chr(10).join(tools_summary)}

To run a tool, respond ONLY with:
TOOL_CALL: {{"endpoint": "/api/...", "params": {{...}}}}

If you want to explain something, just talk.
"""
        
        self.ui.add_gpt_log("Thinking of next steps...")
        response = self.gpt.generate_response(task, system_prompt)
        
        self.ui.add_gpt_log(response)
        
        if "TOOL_CALL:" in response:
            try:
                call_str = response.split("TOOL_CALL:")[1].strip()
                call_data = json.loads(call_str)
                
                endpoint = call_data.get("endpoint")
                params = call_data.get("params")
                
                self.ui.add_hex_log(f"Executing {endpoint} with {params}")
                result = self.hex.run_tool(endpoint, params)
                self.ui.add_hex_log(f"Result: {json.dumps(result)[:100]}...")
                
                # Feed back to GPT
                self.ui.add_gpt_log("Processing tool results...")
                follow_up = f"Tool result for {endpoint}: {json.dumps(result)}"
                next_step = self.gpt.generate_response(follow_up, system_prompt)
                self.ui.add_gpt_log(next_step)
            except Exception as e:
                self.ui.add_hex_log(f"[red]Error parsing tool call: {e}[/]")

if __name__ == "__main__":
    app = BlkHatApp()
    app.run()
