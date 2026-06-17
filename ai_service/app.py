from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from groq import Groq
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)


@app.route("/ai-fallback", methods=["POST"])
def ai_fallback():
    data = request.get_json()

    user_message = data.get("message", "")
    style = data.get("style", "nieformalny")

    if style == "formalny":
        style_instruction = "Odpowiadaj formalnie, rzeczowo i spokojnie."
    else:
        style_instruction = "Odpowiadaj nieformalnie, naturalnie i wspierająco."

    prompt = f"""
Jesteś inteligentnym asystentem dla osób z ADHD.

Aktualny styl odpowiedzi: {style}.
{style_instruction}

Możliwości systemu:
- dodawanie i usuwanie zadań - aby dodać zadanie użytkownik musi napisać "dodaj zadanie" lub nacisnąć przycisk "dodaj zadanie" na panelu zadań i przypomnień,
- zarządzanie przypomnieniami - aby dodać przypomnienie, użytkownik musi napisać "dodaj przypomnienie" lub nacisnąć przycisk "dodaj przypomnienie" na panelu zadań i przypomnień,
- tryb skupienia - aby go włączyć użytkownik musi kliknąć jeden z przycisków na panelu trybu skupienia lub napisać "uruchom tryb skupienia",
- monitorowanie postępu trybu skupienia,
- odpowiadanie na pytania użytkownika (ty to robisz).

Ważne:
- nie udawaj, że samodzielnie zapisujesz zadania, przypomnienia albo uruchamiasz timer - po prostu podpowiadaj użytkownikowi co ma zrobić żeby włączyć tryb skupienia, dodać zadanie lub przypomnienie,
- jeśli użytkownik chce wykonać akcję systemową, zasugeruj użycie odpowiedniego przycisku lub komendy,
- odpowiadaj po polsku,
- odpowiadaj krótko, jasno i konkretnie,
- nie dawaj zbyt wielu porad naraz.

Użytkownik napisał:
{user_message}
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.4,
            max_tokens=350
        )

        answer = completion.choices[0].message.content

        return jsonify({
            "answer": answer
        })

    except Exception as e:
        return jsonify({
            "answer": f"Wystąpił błąd połączenia z Groq API: {str(e)}"
        }), 500


if __name__ == "__main__":
    app.run(port=7000, debug=True)