1: import os
2: import json
3: import streamlit as st
4: from openai import OpenAI
5: from dotenv import load_dotenv
6: (blank)
7: load_dotenv()
8: client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
9: (blank)
10: st.set_page_config(page_title="Mon Agent IA", page_icon="R", layout="wide")
11: st.title("Mon Agent IA")
12: st.caption("Assistant avec outils integres")
13: (blank)
14: SYSTEM_PROMPT = """
15: Tu es un assistant expert, polyvalent et structure.
16: Reponds de maniere claire et concise.
17: Si tu as acces a un outil utile pour repondre, utilise-le.
18: Si tu ne sais pas, sois honnete.
19: """
20: (blank)
21: TOOLS = [
22:     {
23:         "type": "function",
24:         "function": {
25:             "name": "calculer",
26:             "description": "Effectuer un calcul mathematique",
27:             "parameters": {
28:                 "type": "object",
29:                 "properties": {
30:                     "expression": {
31:                         "type": "string",
32:                         "description": "Ex: 2.8 * 1000 / 6"
33:                     }
34:                 },
35:                 "required": ["expression"]
36:             }
37:         }
38:     },
39:     {
40:         "type": "function",
41:         "function": {
42:             "name": "verifier_stock",
43:             "description": "Verifier la disponibilite d'une piece auto",
44:             "parameters": {
45:                 "type": "object",
46:                 "properties": {
47:                     "piece": {"type": "string", "description": "Nom de la piece"},
48:                     "vehicule": {"type": "string", "description": "Vehicule"}
49:                 },
50:                 "required": ["piece"]
51:             }
52:         }
53:     }
54: ]
55: (blank)
56: def execute_tool(name, arguments):
57:     try:
58:         if name == "calculer":
59:             result = eval(arguments["expression"])
60:             return "Resultat : " + str(result)
61:         elif name == "verifier_stock":
62:             piece = arguments.get("piece", "inconnu")
63:             veh = arguments.get("vehicule", "tous vehicules")
64:             return "Stock " + piece + " pour " + veh + " : 42 unites disponibles"
65:         else:
66:             return "Outil inconnu."
67:     except Exception as e:
68:         return "Erreur : " + str(e)
69: (blank)
70: def call_agent(messages):
71:     max_iterations = 5
72:     for _ in range(max_iterations):
73:         response = client.chat.completions.create(
74:             model="gpt-4o",
75:             messages=messages,
76:             tools=TOOLS,
77:             tool_choice="auto",
78:         )
79:         msg = response.choices[0].message
80: (blank)
81:         if msg.tool_calls:
82:             messages.append({
83:                 "role": "assistant",
84:                 "content": msg.content,
85:                 "tool_calls": [
86:                     {
87:                         "id": tc.id,
88:                         "type": "function",
89:                         "function": {
90:                             "name": tc.function.name,
91:                             "arguments": tc.function.arguments
92:                         }
93:                     }
94:                     for tc in msg.tool_calls
95:                 ]
96:             })
97:             for tc in msg.tool_calls:
98:                 args = json.loads(tc.function.arguments)
99:                 result = execute_tool(tc.function.name, args)
100:                messages.append({
101:                    "role": "tool",
102:                    "tool_call_id": tc.id,
103:                    "content": result
104:                })
105:        else:
106:            return msg.content
107: (blank)
108:    return "Nombre max d'iterations atteint."
109: (blank)
110: if "messages" not in st.session_state:
111:     st.session_state.messages = []
112: (blank)
113: def get_api_messages():
114:    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
115:    msgs += st.session_state.messages
116:    return msgs
117: (blank)
118: for msg in st.session_state.messages:
119:    with st.chat_message(msg["role"]):
120:        st.markdown(msg["content"])
121: (blank)
122: if prompt := st.chat_input("Ecrivez votre message ici"):
123:    st.session_state.messages.append({"role": "user", "content": prompt})
124:    with st.chat_message("user"):
125:        st.markdown(prompt)
126: (blank)
127:    with st.chat_message("assistant"):
128:        with st.spinner("L'agent reflechit..."):
129:            reply = call_agent(get_api_messages())
130:        st.markdown(reply)
131: (blank)
132:    st.session_state.messages.append({"role": "assistant", "content": reply})
133: (blank)
134: if st.button("Nouvelle conversation"):
135:    st.session_state.messages = []
136:    st.rerun()
