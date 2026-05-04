from openai import AzureOpenAI
import os

client = AzureOpenAI(
    api_key=os.getenv("AOAI_KEY"),
    api_version="2024-12-01-preview",
    azure_endpoint=os.getenv("AOAI_ENDPOINT"),
)

async def call_aoai(deployment: str, body: dict):
    try:
        messages = body.get("messages", [])

        clean_messages = []
        for m in messages:
            content = m["content"]
            if isinstance(content, list):
                content = " ".join(
                    part["text"] for part in content
                    if isinstance(part, dict) and part.get("type") == "text"
                )
            clean_messages.append({"role": m["role"], "content": str(content)})

        print(f"deployment={deployment} messages={clean_messages}")

        response = client.chat.completions.create(
            model=deployment,
            messages=clean_messages,
            max_tokens=200
        )

        return {
            "id": "chatcmpl-123",
            "object": "chat.completion",
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": response.choices[0].message.content
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            }
        }

    except Exception as e:
        print("AZURE ERROR:", str(e))
        return {
            "id": "chatcmpl-error",
            "object": "chat.completion",
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": f"ERROR: {str(e)}"
                    },
                    "finish_reason": "stop"
                }
            ]
        }