
```python
import os
import json
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ─── CONFIG PAGE ─────────────────────────────────────
st.set_page_config(page_title="Mon Agent IA", page_icon="🤖", layout="wide")
st.title("🤖 Mon Agent IA")
st.caption("Assistant avec outils intégrés")

# ─── PERSONA ─────────────────────────────────────────
SYSTEM_PROMPT = """
Tu es un assistant expert, polyvalent et structuré.
Réponds de manière claire et concise.
Si tu as accès à un outil utile pour répondre, utilise-le.
Si tu ne sais pas, sois honnête.
"""

# ─── OUTILS ──────────────────────────────────────────
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculer",
            "description": "Effectuer un calcul mathématique",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Ex: '2.8 * 1000 / 6'"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "verifier_stock",
            "description": "Vérifier la disponibilité d'une pièce auto",
            "parameters": {
                "type": "object",
                "properties": {
                    "piece": {"type": "string", "description": "Nom de la pièce"},
                    "vehicule": {"type": "string", "description": "Véhicule (ex: Passat B4 VR6 AAA)"}
                },
                "required": ["piece"]
            }
        }
    }
]

def execute_tool(name: str, arguments: dict) -> str:
    try:
        if name == "calculer":
            result = eval(arguments["expression"])
            return f"Résultat : {result}"

        elif name == "verifier_stock":
            piece = arguments.get("piece", "inconnu")
            veh = arguments.get("vehicule", "tous véhicules")
            return f"Stock '{piece}' pour {veh} : ✅ 42 unités disponibles (magasin Lyon)"

        else:
            return f"Outil '{name}' inconnu."

    except Exception as e:
        return f"Erreur : {str(e)}"


# ─── BOUCLE AGENT ────────────────────────────────────
def call_agent(messages: list) -> str:
    max_iterations = 5
    for _ in range(max_iterations):
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        choice = response.choices[0]
        msg = choice.message

        if msg.tool_calls:
            messages.append({
                "role": "assistant",
                "content": msg.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in msg.tool_calls
                ]
            })

            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments)
                result = execute_tool(tc.function.name, args)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result
                })

        else:
            return msg.content

    return "⚠️ Nombre max d'itérations atteint."


# ─── HISTORIQUE ──────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

def get_api_messages():
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    msgs += st.session_state.messages
    return msgs

# ─── AFFICHAGE ───────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ─── INPUT ───────────────────────────────────────────
if prompt := st.chat_input("💬 Écrivez votre message…"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("🤔 L'agent réfléchit…"):
            reply = call_agent(get_api_messages())
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})

# ─── RESET ───────────────────────────────────────────
if st.button("🗑 ️ Nouvelle conversation"):
    st.session_state.messages = []
    st.rerun()
```

4. En bas → **`Commit changes`**

---

## Vérification finale

Vous devriez maintenant voir :
```
📄 app.py
📄 requirements.txt
```
