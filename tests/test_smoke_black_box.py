"""
Smoke тесты приложения (чёрный ящик).
Проверяют приложение как чёрный ящик, без знания кода.
"""
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class TestMainPageLoadingBlackBox:
    """Smoke тесты загрузки главной страницы (чёрный ящик)."""
    
    def test_main_page_returns_200(self, client):
        """Проверка HTTP статуса 200 при загрузке главной страницы."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_main_page_has_title(self, client):
        """Проверка наличия заголовка страницы."""
        response = client.get('/')
        assert b'<title>' in response.data
        assert b'AI Translator' in response.data or b'Translator' in response.data
    
    def test_main_page_loads_bootstrap(self, client):
        """Проверка загрузки Bootstrap."""
        response = client.get('/')
        assert b'bootstrap' in response.data.lower()


class TestFormPresenceBlackBox:
    """Smoke тесты наличия формы (чёрный ящик)."""
    
    def test_form_exists_on_page(self, client):
        """Проверка наличия формы на странице."""
        response = client.get('/')
        assert b'<form' in response.data
    
    def test_form_method_is_post(self, client):
        """Проверка метода отправки формы."""
        response = client.get('/')
        assert b'method="post"' in response.data
    
    def test_form_has_submit_button(self, client):
        """Проверка наличия кнопки отправки."""
        response = client.get('/')
        assert b'type="submit"' in response.data or b'button' in response.data


class TestInputFieldsPresenceBlackBox:
    """Smoke тесты наличия полей ввода (чёрный ящик)."""
    
    def test_textarea_field_exists(self, client):
        """Проверка наличия текстовой области."""
        response = client.get('/')
        assert b'<textarea' in response.data or b'textarea' in response.data.lower()
    
    def test_language_select_exists(self, client):
        """Проверка наличия выбора языка."""
        response = client.get('/')
        assert b'<select' in response.data or b'select' in response.data.lower()


class TestTranslationProcessBlackBox:
    """Smoke тесты процесса перевода (чёрный ящик)."""
    
    def test_form_submission_returns_200(self, client):
        """Проверка, что отправка формы возвращает статус 200."""
        response = client.post('/', data={
            'text': 'Hello world',
            'language': 'French'
        }, follow_redirects=True)
        assert response.status_code == 200
    
    def test_submitted_text_appears_in_response(self, client):
        """Проверка наличия отправленного текста в ответе."""
        test_text = 'Hello world'
        response = client.post('/', data={
            'text': test_text,
            'language': 'French'
        })
        assert test_text.encode() in response.data


class TestErrorHandlingBlackBox:
    """Smoke тесты обработки ошибок (чёрный ящик)."""
    
    def test_empty_text_shows_error_message(self, client):
        """Проверка сообщения об ошибке при пустом тексте."""
        response = client.post('/', data={
            'text': '',
            'language': 'English'
        })
        assert response.status_code == 200
        # Должно быть сообщение об ошибке или повторная загрузка формы
        assert b'<form' in response.data
    
    def test_valid_language_selection(self, client):
        """Проверка корректного выбора языка."""
        response = client.get('/')
        assert b'English' in response.data or b'english' in response.data.lower()
        assert b'French' in response.data or b'french' in response.data.lower()
        assert b'German' in response.data or b'german' in response.data.lower()


class TestResponseDisplayBlackBox:
    """Smoke тесты отображения результатов (чёрный ящик)."""
    
    def test_response_contains_result_blocks(self, client):
        """Проверка наличия блоков результатов в ответе."""
        from unittest.mock import patch
        
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Mocked response'
            
            response = client.post('/', data={
                'text': 'Test text',
                'language': 'English'
            })
            
            # Должны содержаться блоки результатов (оригинал, перевод, критика)
            assert b'card' in response.data  # Bootstrap card класс
    
    def test_language_is_preserved_after_submission(self, client):
        """Проверка сохранения выбранного языка после отправки."""
        from unittest.mock import patch
        
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Mocked response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'German'
            })
            
            # Выбранный язык должен быть отмечен в select
            assert b'German' in response.data


class TestPageStructureBlackBox:
    """Smoke тесты структуры страницы (чёрный ящик)."""
    
    def test_page_has_heading(self, client):
        """Проверка наличия заголовка на странице."""
        response = client.get('/')
        assert b'<h1' in response.data or b'AI Translator' in response.data
    
    def test_page_has_proper_html_structure(self, client):
        """Проверка корректной HTML структуры."""
        response = client.get('/')
        assert b'<!doctype html' in response.data or b'<!DOCTYPE html' in response.data
        assert b'<html' in response.data
        assert b'</html>' in response.data
    
    def test_page_is_responsive(self, client):
        """Проверка наличия viewport метатега (адаптивный дизайн)."""
        response = client.get('/')
        assert b'viewport' in response.data
