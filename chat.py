import os   
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()


client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

chat = client.chats.create(
    model="gemini-3.5-flash",
    config=types.GenerateContentConfig(
        system_instruction="Tum ek dost jaise teacher ho. Hinglish mein chhote aur saral jawab do.",
    ),
)

while True:

    sawal = input("Aap: ")
    if sawal == "bye":
        break

    print("AI: ", end="")

    for chunk in chat.send_message_stream(sawal):
        print(chunk.text, end="", flush=True)
