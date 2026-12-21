
from ddgs import DDGS
from langchain_core.tools import tool


@tool
def search_internet(query: str) -> str:
    """
    Ищет актуальную информацию в интернете.
    Используй этот инструмент, когда пользователь спрашивает
    о фактах, людях, событиях, новостях или другой информации,
    которую нужно проверить в интернете.
    В query передавай поисковый запрос.
    """
    try:
        results = DDGS().text(
            query,
            max_results=5,
        )

        if not results:
            return "По этому запросу ничего не найдено."

        output = []

        for i, item in enumerate(results, start=1):
            title = item.get("title", "Без названия")
            url = item.get("href", "")
            body = item.get("body", "")

            output.append(
                f"Результат {i}\n"
                f"Название: {title}\n"
                f"Ссылка: {url}\n"
                f"Описание: {body}\n"
            )

        return "\n".join(output)

    except Exception as error:
        return f"Ошибка поиска в интернете: {error}"
