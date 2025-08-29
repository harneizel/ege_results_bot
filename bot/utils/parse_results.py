from bot.utils.user_agent import user_agents
from playwright.async_api import async_playwright
import random
import asyncio
from bs4 import BeautifulSoup

def decode_results(results):
    if results and len(results)>=1:
        text=""
        for r in results:
            text+= f"{r['предмет']}: {r['балл']} ({r['статус']})\n"
        return text
    else:
        return False


async def func_parse(session_key: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)  # False — если хочешь видеть браузер
        context = await browser.new_context(
            user_agent=random.choice(user_agents),
            locale='ru-RU',
        )

        # Устанавливаем куки для checkege.rustest.ru
        await context.add_cookies([{
            "name": "Participant",
            "value": session_key,  # Твой полный токен
            "domain": "checkege.rustest.ru",  # Без https://
            "path": "/",
            "httpOnly": False,
            "secure": True,
            "sameSite": "None"
        }])

        page = await context.new_page()

        # Переходим на страницу экзаменов
        await page.goto("https://checkege.rustest.ru/exams", wait_until="networkidle", timeout=10000)

        # Ждём таблицу результатов
        await page.wait_for_selector("#table-container table")

        # Извлекаем HTML таблицы
        html = await page.inner_html("#table-container")

        # Обработка с BeautifulSoup (или можно использовать page.locator())

        soup = BeautifulSoup(html, 'html.parser')

        results = []
        for row in soup.find_all("tr")[1:]:
            cells = row.find_all("td")
            if len(cells) < 5:
                continue
            subject = cells[1].text.strip()
            score = cells[2].text.strip()
            status = cells[4].text.strip()

            if score and score.lower() not in ('', 'нет', 'результат скрыт'):
                results.append({
                    'предмет': subject,
                    'балл': score,
                    'статус': status,
                })

        print(f"Найдено обработанных результатов: {len(results)}")


        await browser.close()
        return decode_results(results), len(results)




