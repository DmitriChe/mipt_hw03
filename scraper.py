"""
Модуль для парсинга данных книг с сайта books.toscrape.com.
Включает функции для обхода страниц, извлечения информации о книге
и запуска ежедневного сбора данных.
"""

import time
import requests
import schedule
from bs4 import BeautifulSoup


def get_book_data(book_url: str, session: requests.Session) -> dict:
    """
    Извлечение данных о книге по url с использованием переданной сессии для HTTP-запроса
    
    Parameters:
        book_url (str): URL страницы с информацией о книге.
        session (requests.Session): сессия для выполнения HTTP-запросов
    
    Returns:
        book_data (dict): Словарь с информацией о книге
    """

    response = session.get(book_url)
    soup = BeautifulSoup(response.content, 'html.parser')

    book_data = {}
    book_data['title'] = soup.find('h1').get_text(strip=True)
    book_data['price'] = soup.find('p', class_='price_color').get_text(strip=True)
    book_data['rating'] = soup.find('p', class_='star-rating').get('class')[1]

    description_div = soup.find('div', id='product_description')
    if description_div:
        book_data['description'] = description_div.find_next_sibling('p').get_text(strip=True)
    else:
        book_data['description'] = None

    table = soup.find('table', class_='table-striped')
    for row in table.find_all('tr'):
        key = row.find('th').get_text(strip=True).lower()
        value = row.find('td').get_text(strip=True)
        book_data[key] = value

    return book_data


def scrape_books(is_save: bool = False):
    """
    Обход всех страниц каталога с парсингом данных книг и опцией сохранения в файл

    Parameters:
       is_save (bool): флаг на сохранение данных в файл

    Returns:
       all_books_data (list): список словарей с информацией о всех книгах в каталоге
    """

    base_url = 'http://books.toscrape.com/catalogue/page-{}.html'
    all_books_data = []
    page_num = 1

    with requests.Session() as session:
        while True:
            url = base_url.format(page_num)
            response = session.get(url)

            if response.status_code != 200:
                break

            soup = BeautifulSoup(response.content, 'html.parser')
            book_links = soup.find_all('h3')

            if not book_links:
                break

            for h3 in book_links:
                a = h3.find('a')
                book_url = 'http://books.toscrape.com/catalogue/' + a.get('href').replace('../../../', '')
                book_data = get_book_data(book_url, session)
                all_books_data.append(book_data)

            page_num += 1

    if is_save:
        with open('books_data.txt', 'w', encoding='utf-8') as f:
            for book in all_books_data:
                f.write(str(book) + '\n')

    return all_books_data


def run_daily_scrape(run_time: str = "19:00", sleep_interval: int = 10):
    """
    Автоматически запускает сбор данных о книгах один раз в день в заданное время,
    используя указанный интервал проверки расписания.

    Parameters:
        run_time (str): время ежедневного запуска (формат 'чч:мм'), по умолчанию '19:00'.
        sleep_interval (int): интервал (в секундах) между проверками расписания, по умолчанию 10 секунд.
    """

    def task():
        scrape_books(is_save=True)

    schedule.every().day.at(run_time).do(task)

    while True:
        schedule.run_pending()
        time.sleep(sleep_interval)
