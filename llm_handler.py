import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "deepseek-llm:7b-chat"

def ask_llm(title: str, description: str) -> str:
    """
    Sends only the title and description of the Jira issue
    to DeepSeek R1 via local Ollama for technical analysis.
    """
    system_prompt = (
        "Answer the following directly." 
        "You are an AI specialized in technical project management and software engineering. "
        "You will be provided only a Jira issue's title and description. "
        "Your job is to provide a deeply technical analysis of what the issue may imply, "
        "possible system impacts, edge cases, dependencies, and risks. "
        "Keep the response professional and highly technical."
    )

    user_prompt = f"Issue Title: {title}\nIssue Description: {description}\n\nProvide a technical analysis."

    # Combine system + user instructions
    full_prompt = f"{system_prompt}\n\n{user_prompt}"

    body = {
        "model": MODEL,
        "prompt": full_prompt,
        "options": {
            "temperature": 0.2
        }
    }

    try:
        response = requests.post(OLLAMA_URL, json=body, stream=True)
        response.raise_for_status()
        # Ollama streams JSON objects line by line
        output = ""
        for line in response.iter_lines():
            if line:
                data = line.decode("utf-8")
                if '"response"' in data:
                    # crude parsing to extract response text
                    text = data.split('"response":"')[1].split('"')[0]
                    output += text
        return output.strip()
    except Exception as e:
        return f" LLM call failed: {e}"
