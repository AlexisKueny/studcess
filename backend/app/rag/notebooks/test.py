import sys
sys.path.insert(0, "c:/Users/alexi/studcess")

from config import GENERATION_MODEL, open_router_client

res = open_router_client.chat.send(
    model=GENERATION_MODEL,
    messages=[{"role": "user", "content": "Reply with OK"}],
)
print(res.choices[0].message.content)