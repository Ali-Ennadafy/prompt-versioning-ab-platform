import os
import ollama


MODEL_NAME = "qwen2.5:1.5b"
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")


client = ollama.Client(host=OLLAMA_HOST)


def generate_response(prompt: str) -> str:
    """
    Send a prompt to the Ollama model
    and return the generated response.
    """

    response = client.generate(
        model=MODEL_NAME,
        prompt=prompt
    )

    return response["response"].strip()