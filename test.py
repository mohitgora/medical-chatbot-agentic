from app.agent import graph

config = {
    "configurable": {
        "thread_id": "user_123"
    }
}

result = graph.invoke(
    {
        "question": "What causes headaches?",
        "history": [],
        "image_description": "",
        "kb": [],
        "web": [],
        "answer": "",
        "route": ""
    },
    config=config
)

print("\n========== SOCHAI RESPONSE ==========\n")

print(result["answer"])

print("\n========== ROUTE ==========\n")

print(result["route"])

print("\n========== PDF SOURCES ==========\n")

for source in result["kb"]:
    print("Page:", source["page"])
    print("Score:", source["score"])

print("\n========== WEB SOURCES ==========\n")

for source in result["web"]:
    print("Title:", source["title"])
    print("URL:", source["url"])