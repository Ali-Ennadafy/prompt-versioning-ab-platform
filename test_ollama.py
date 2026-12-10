from app.llm_service import generate_response


prompt = """
You are a customer support assistant.

A customer named Ahmed says:
"My order has not arrived yet."

Write a short and professional response.
"""

response = generate_response(prompt)

print("\nGenerated Response:")
print(response)