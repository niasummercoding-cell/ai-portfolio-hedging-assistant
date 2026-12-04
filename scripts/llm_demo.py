
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# 1. Load environment variables from the project root
project_root = Path(__file__).resolve().parent.parent
load_dotenv(project_root / ".env")

# 2. Initialize the OpenAI API client
client = OpenAI()

# 3. Send a prompt to the model
response = client.responses.create(
    model="gpt-6-luna",
    instructions=(
        "You are an educational assistant explaining "
        "stock options to beginners. Be concise and "
        "avoid personalized investment recommendations."
    ),
    input=(
        "Explain what a protective put is and why "
        "someone might use it to hedge a stock holding."
    )
)

# 4. Display the model's response
print(response.output_text)

# 5. Inspect token usage
print("Token usage:", response.usage)
