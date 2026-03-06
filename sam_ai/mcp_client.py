import subprocess
import json
import os
import threading
import time
from .config import Config
from .logger import sys_logger

class TestSpriteClient:
    def __init__(self):
        self.process = None
        self.lock = threading.Lock()
        self.request_id = 1
        # Set npx path explicitly as we found it in the inspection
        self.npx_path = r"C:\Program Files\nodejs\npx.cmd" 
        self.server_command = [self.npx_path, "-y", "@testsprite/testsprite-mcp@latest"]
        self.api_key = "sk-user-53TbyFIjIsMGgaNnVRy47FaxTvD_atDA_PRjKluI9LIyoMtJBw53dk1vZKOqQfZoziTNDdY7fijytVJ7k0PJL-jvBCx49yztyCOHRiI0ZrBpsoDDUTxA-OxsyxejmuXP-QE"

    def start(self):
        """Start the MCP server process."""
        if self.process and self.process.poll() is None:
            return  # Already running

        sys_logger.log("Starting TestSprite MCP server...", "INFO")
        env = os.environ.copy()
        env["API_KEY"] = self.api_key
        # Add Node.js to PATH
        nodejs_dir = r"C:\Program Files\nodejs"
        env["PATH"] = nodejs_dir + os.pathsep + env.get("PATH", "")

        try:
            self.process = subprocess.Popen(
                self.server_command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env,
                text=True,
                bufsize=1  # Line buffered
            )
            
            # Start stderr reader thread
            def log_stderr():
                while self.process and self.process.poll() is None:
                    line = self.process.stderr.readline()
                    if line:
                        sys_logger.log(f"MCP STDERR: {line.strip()}", "ERROR")
                    else:
                        break
            
            t = threading.Thread(target=log_stderr, daemon=True)
            t.start()
            
            # Initialize
            self._send_request("initialize", {
                "protocolVersion": "0.1.0",
                "capabilities": {},
                "clientInfo": {"name": "sam_ai", "version": "1.0"}
            })
            self._send_notification("notifications/initialized", {})
            sys_logger.log("TestSprite MCP server started and initialized.", "INFO")
            
        except Exception as e:
            sys_logger.log(f"Failed to start TestSprite MCP: {e}", "ERROR")

    def _send_request(self, method, params):
        """Send a JSON-RPC request and wait for the response."""
        if not self.process:
            self.start()

        with self.lock:
            req_id = self.request_id
            self.request_id += 1
        
        request = {
            "jsonrpc": "2.0",
            "id": req_id,
            "method": method,
            "params": params
        }
        
        try:
            json_req = json.dumps(request)
            self.process.stdin.write(json_req + "\n")
            self.process.stdin.flush()
            
            # Simple synchronous read (this is a basic implementation, a real one would be async)
            # We read line by line. The server should reply with a single line JSON.
            while True:
                line = self.process.stdout.readline()
                if not line:
                    raise Exception("Server closed connection")
                
                try:
                    response = json.loads(line)
                    if response.get("id") == req_id:
                        if "error" in response:
                            raise Exception(response["error"]["message"])
                        return response.get("result")
                except json.JSONDecodeError:
                    continue # Skip non-json debug lines if any

        except Exception as e:
            sys_logger.log(f"RPC Error ({method}): {e}", "ERROR")
            return None

    def _send_notification(self, method, params):
        if not self.process:
            return
        request = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params
        }
        self.process.stdin.write(json.dumps(request) + "\n")
        self.process.stdin.flush()

    def call_tool(self, name, arguments):
        """Call a specific tool on the MCP server."""
        sys_logger.log(f"Calling tool: {name}", "INFO")
        return self._send_request("tools/call", {
            "name": name,
            "arguments": arguments
        })

    # Wrapper methods for specific TestSprite actions
    
    def bootstrap_project(self, project_path):
        # Infer type (frontend/backend) - simplified for now
        # Check files to guess
        is_frontend = os.path.exists(os.path.join(project_path, "package.json")) # simplified
        project_type = "frontend" if is_frontend else "backend" 
        
        return self.call_tool("testsprite_bootstrap", {
            "localPort": 3000, # Default assumption, user might need to change
            "pathname": "",
            "type": project_type,
            "projectPath": project_path,
            "testScope": "codebase"
        })

    def generate_prd(self, project_path):
        return self.call_tool("testsprite_generate_standardized_prd", {
            "projectPath": project_path
        })

    def generate_test_plan(self, project_path):
        # We'll try backend first as it's safer for generic python projects, 
        # or check logic (omitted for brevity, defaulting to backend for non-web)
        return self.call_tool("testsprite_generate_backend_test_plan", {
            "projectPath": project_path
        })

    def execute_tests(self, project_path, project_name):
        return self.call_tool("testsprite_generate_code_and_execute", {
            "projectName": project_name,
            "projectPath": project_path,
            "testIds": [],
            "additionalInstruction": ""
        })

mcp_client = TestSpriteClient()
