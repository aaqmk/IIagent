from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from modules.model import model
from modules.system_prompt import SYSTEM_PROMPT
from tools.json_database import create_database, list_databases, add_record, list_records, search_records, update_record, delete_record
from tools.web_search import search_internet

agent = create_agent(
    model=model,
    tools=[create_database, list_databases, add_record, list_records, search_records, update_record, delete_record, search_internet,],
    system_prompt=SYSTEM_PROMPT,
    checkpointer=InMemorySaver(),
)
CONFIG = {"configurable": {"thread_id": "json-database-agent"}}


def run_cycle():
    print("ИИ-агент JSON-баз данных запущен.")
    print("Примеры: «создай базу студентов», «покажи базы». Для выхода: выход")
    while True:
        try:
            text = input("\nВы: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nРабота завершена.")
            break
        if text.lower() in {"выход", "exit", "quit"}:
            print("До свидания!")
            break
        if not text:
            continue
        try:
            result = agent.invoke({"messages": [HumanMessage(content=text)]}, config=CONFIG)
            print("\nАгент:", result["messages"][-1].content)
        except Exception as exc:
            print(f"\nОшибка выполнения: {exc}")
