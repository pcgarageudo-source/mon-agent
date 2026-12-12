import os
import json
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.set_page_config(page_title="Mon Agent IA", layout="wide")
st.title("Mon Agent IA")
st.caption("Assistant avec outils integres")

SYSTEM_PROMPT = (
    "Tu es un assistant expert, polyvalent et structure. "
    "Reponds de maniere claire et concise. "
    "Si tu as acces a un outil utile pour repondre, utilise-le. "
    "Si tu ne sais pas, sois honnete."
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculer",
            "description": "Effectuer un calcul mathematique",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Ex: 2.8 * 1000 / 6"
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
            "description": "Verifier la disponibilite d une piece auto",
            "parameters": {
                "type": "object",
                "properties": {
                    "piece": {"type": "string", "description": "Nom de la piece"},
                    "vehicule": {"type": "string", "description": "Vehicule"}
                },
                "required": ["piece"]
            }
        }
    }
]

def execute_tool(name, arguments):
    try:
        if name == "calculer":
            result = eval(arguments["expression"])
            return "Resultat : " + str(result)
        elif name == "verifier_stock":
            piece = arguments.get("piece", "inconnu")
            veh = arguments.get("vehicule", "tous vehicules")
            return "Stock " + piece + " pour " + veh + " : 42 unites disponibles"
        else:
            return "Outil inconnu."
    except Exception as e:
        return "Erreur : " + str(e)

def call_agent(messages):
    max_iterations = 5
    for _ in range(max_iterations):
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        msg = response.choices[0].message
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
    return "Nombre max d iterations atteint."

if "messages" not in st.session_state:
    st.session_state.messages = []

def get_api_messages():
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    msgs += st.session_state.messages
    return msgs

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ecrivez votre message ici"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("L agent reflechit..."):
            reply = call_agent(get_api_messages())
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})

if st.button("Nouvelle conversation"):
    st.session_state.messages = []
    st.rerun()
