"""
Модуль для с юнит-тестами для функций модуля scraper.py
"""

import sys
import os
import pytest
import requests
sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))
from scraper import get_book_data, scrape_books

@pytest.fixture
def sample_book_url():
    # Во избежание дублирования кода и для лаконичности тестовая ссылка организована в виде фикстуры, возвращающей url для тестов
    return "http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"

def test_book_data_keys(sample_book_url):
    """Проверяет, что возвращаются основные ключи и они не пустые"""
    with requests.Session() as session:
        data = get_book_data(sample_book_url, session)
    expected_keys = {'title', 'price', 'rating', 'description', 'upc', 'product type', 'price (excl. tax)', 'price (incl. tax)', 'tax', 'availability', 'number of reviews'}
    assert expected_keys.issubset(data.keys())
    assert isinstance(data, dict)
    assert data['title']

def test_book_title(sample_book_url):
    """Проверяет, что название книги корректно парсится"""
    with requests.Session() as session:
        data = get_book_data(sample_book_url, session)
    assert data['title'] == "A Light in the Attic"

def test_scrape_books_returns_list():
    """Проверяет, что scrape_books возвращает список с элементами-словами и каждый элемент содержит ключ 'title'."""
    books = scrape_books(is_save=False)
    assert isinstance(books, list)
    assert len(books) > 0
    assert isinstance(books[0], dict)
    assert 'title' in books[0]
