import requests
import logging

class HexClient:
    def __init__(self, base_url="http://localhost:8888"):
        self.base_url = base_url
        self.logger = logging.getLogger("HexClient")

    def get_tools(self):
        try:
            response = requests.get(f"{self.base_url}/api/tools")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            self.logger.error(f"Failed to get tools: {e}")
            return None

    def run_tool(self, endpoint, params):
        try:
            # Most tools seem to be POST
            url = f"{self.base_url}{endpoint}"
            response = requests.post(url, json=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            self.logger.error(f"Failed to run tool {endpoint}: {e}")
            return {"success": False, "error": str(e)}

if __name__ == "__main__":
    client = HexClient()
    tools = client.get_tools()
    if tools:
        print(f"Loaded {tools['total']} tools.")
