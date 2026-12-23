
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:3b"


def generate_answer(messages):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.1
            }
        },
        timeout=300
    )

    response.raise_for_status()

    return response.json()["message"]["content"]


if __name__ == "__main__":

    answer = generate_answer([
        {
            "role": "user",
            "content": "What is cryptography?"
        }
    ])

    print(answer)
