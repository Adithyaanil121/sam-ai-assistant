from sam_ai.mcp_client import mcp_client
import os
import json
import time

PROJECT_PATH = r"c:\Users\Victus\Desktop\ai"

def run_workflow():
    print(f"Starting TestSprite workflow for: {PROJECT_PATH}")
    
    # Debug: List tools first
    print("\n--- Debug: Listing Tools ---")
    tools = mcp_client._send_request("tools/list", {})
    print("Tools List:", json.dumps(tools, indent=2) if tools else "Failed to list tools")

    # 1. Bootstrap
    print("\n--- 1. Bootstrapping ---")
    config_path = os.path.join(PROJECT_PATH, ".testsprite", "config.json")
    if os.path.exists(config_path):
        print("Project already bootstrapped (config.json exists). Skipping.")
    else:
        print("Calling bootstrap_project...")
        res = mcp_client.bootstrap_project(PROJECT_PATH)
        print("Bootstrap Result:", json.dumps(res, indent=2))
        time.sleep(2) # Give it a moment

    # 2. Generate PRD
    print("\n--- 2. Generating PRD ---")
    res = mcp_client.generate_prd(PROJECT_PATH)
    print("PRD Generation Result:", json.dumps(res, indent=2))
    
    # 3. Generate Test Plan
    print("\n--- 3. Generating Test Plan ---")
    res = mcp_client.generate_test_plan(PROJECT_PATH)
    print("Test Plan Generation Result:", json.dumps(res, indent=2))

    # 4. Execute Tests
    project_name = os.path.basename(PROJECT_PATH)
    print(f"\n--- 4. Executing Tests for {project_name} ---")
    res = mcp_client.execute_tests(PROJECT_PATH, project_name)
    print("Test Execution Result:", json.dumps(res, indent=2))

if __name__ == "__main__":
    run_workflow()
