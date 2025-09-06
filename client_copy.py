# client_copy.py
import requests
from openai import AzureOpenAI
import re
import json

# Azure OpenAI setup
client = AzureOpenAI(
    api_key="yours",  # replace with os.getenv() in production
    api_version="2024-12-01-preview",
    azure_endpoint="https://azureaipick.openai.azure.com/",
)

# MCP server setup
MCP_SERVER = "http://127.0.0.1:9100"

def call_mcp_tool(tool_name, args):
    """Call an MCP tool via HTTP POST."""
    url = f"{MCP_SERVER}/tool/{tool_name}"
    resp = requests.post(url, json=args)
    return resp.json().get("result")

def extract_tool_command(reply):
    """Detect TOOL calls like TOOL:tool_name:{json_args}"""
    match = re.search(r"TOOL:(\w+):(.*)", reply)
    if match:
        tool_name = match.group(1)
        try:
            args = json.loads(match.group(2))
        except json.JSONDecodeError:
            args = {}
        return tool_name, args
    return None, None

def main():
    print("🤖 Azure OpenAI + MCP Demo (Tool-Forced for Math/Greeting)")
    print("Type 'exit' to quit.\n")

    while True:
        query = input("You: ").strip()
        if query.lower() in {"exit", "quit"}:
            print("👋 Goodbye!")
            break

        # Force model to ALWAYS use TOOL for math/greeting
        system_prompt = """
        You are an AI assistant connected to MCP tools.
        - If the user asks for addition/sum with numbers → respond ONLY with: TOOL:add:{"a":X,"b":Y}
        - If the user greets or says hello → respond ONLY with: TOOL:hello_world:{"name":"<name or 'World'>"}
        - Otherwise, answer normally.
        """

        # Send query to Azure OpenAI
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query},
            ],
        )
        reply = response.choices[0].message.content
        print(f"\nAgent (LLM): {reply}\n")

        # Check if LLM suggested a tool
        tool_name, args = extract_tool_command(reply)
        if tool_name and args:
            print("🧠 LLM decided: I must call a TOOL")
            print(f"👉 Tool Chosen: {tool_name}")
            print(f"👉 With Args: {args}")
            try:
                result = call_mcp_tool(tool_name, args)
                print(f"✅ MCP Tool [{tool_name}] returned: {result}\n")
            except Exception as e:
                print(f"❌ MCP Tool call failed: {e}\n")
        else:
            print("🧠 LLM decided: No tool needed, answering directly.\n")

if __name__ == "__main__":
    main()
