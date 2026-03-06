import subprocess
import json
import sys
import os
import time

# Configuration
NPX_PATH = r"C:\Program Files\nodejs\npx.cmd"
SERVER_COMMAND = [NPX_PATH, "-y", "@testsprite/testsprite-mcp@latest"]
API_KEY = "sk-user-53TbyFIjIsMGgaNnVRy47FaxTvD_atDA_PRjKluI9LIyoMtJBw53dk1vZKOqQfZoziTNDdY7fijytVJ7k0PJL-jvBCx49yztyCOHRiI0ZrBpsoDDUTxA-OxsyxejmuXP-QE"

def run_inspection():
    print(f"Starting MCP server: {' '.join(SERVER_COMMAND)}")
    
    env = os.environ.copy()
    env["API_KEY"] = API_KEY
    # Add Node.js to PATH so npx can find node
    nodejs_dir = r"C:\Program Files\nodejs"
    env["PATH"] = nodejs_dir + os.pathsep + env.get("PATH", "")
    
    # Start the server process
    process = subprocess.Popen(
        SERVER_COMMAND,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=sys.stderr,
        env=env,
        text=True,
        bufsize=0 
    )

    try:
        # 1. Initialize
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "0.1.0",
                "capabilities": {},
                "clientInfo": {"name": "inspector", "version": "1.0"}
            }
        }
        
        print("Sending initialize request...")
        process.stdin.write(json.dumps(init_request) + "\n")
        process.stdin.flush()
        
        # Read response
        response_line = process.stdout.readline()
        if not response_line:
            print("No response from server during initialization.")
            return

        print(f"Initialize response: {response_line}")
        init_response = json.loads(response_line)
        
        # 2. Send initialized notification
        process.stdin.write(json.dumps({
            "jsonrpc": "2.0",
            "method": "notifications/initialized",
            "params": {}
        }) + "\n")
        process.stdin.flush()

        # 3. List Tools
        tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {}
        }
        
        print("Sending tools/list request...")
        process.stdin.write(json.dumps(tools_request) + "\n")
        process.stdin.flush()
        
        response_line = process.stdout.readline()
        if not response_line:
            print("No response from server for tools/list.")
            return

        print(f"Tools response: {response_line}")
        tools_response = json.loads(response_line)
        
        # Pretty print tools
        print("\n=== Available Tools ===")
        if "result" in tools_response and "tools" in tools_response["result"]:
            for tool in tools_response["result"]["tools"]:
                print(f"- Name: {tool['name']}")
                print(f"  Description: {tool.get('description', 'No description')}")
                print(f"  Input Schema: {json.dumps(tool['inputSchema'], indent=2)}")
                print("-" * 30)
        else:
            print("No tools found or error in response.")

    except Exception as e:
        print(f"Error during inspection: {e}")
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()

if __name__ == "__main__":
    run_inspection()
