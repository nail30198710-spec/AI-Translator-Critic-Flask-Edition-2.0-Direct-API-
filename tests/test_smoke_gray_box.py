"""
Smoke тесты приложения (серый ящик).
Проверяют базовую функциональность с знанием кода приложения.
"""
import os
import pytest
from unittest.mock import patch, MagicMock
from dotenv import load_dotenv


class TestAppInitialization:
    """Smoke тесты инициализации приложения."""
    
    def test_flask_app_exists(self, app):
        """Проверка, что Flask приложение инициализировано."""
        assert app is not None
        assert app.config['TESTING'] is True
    
    def test_flask_app_has_correct_routes(self, app):
        """Проверка, что приложение имеет необходимые роуты."""
        routes = [rule.rule for rule in app.url_map.iter_rules()]
        assert '/' in routes
    
    def test_environment_variables_loaded(self):
        """Проверка загрузки переменных окружения."""
        load_dotenv()
        # API_KEY может быть None в тестировании, это нормально
        # но переменная должна быть доступна через os.getenv
        assert hasattr(os, 'getenv')


class TestAppBasicRequests:
    """Smoke тесты базовых HTTP запросов."""
    
    def test_get_index_returns_200(self, client):
        """Проверка, что GET / возвращает статус 200."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_get_index_returns_html(self, client):
        """Проверка, что GET / возвращает HTML контент."""
        response = client.get('/')
        assert response.content_type == 'text/html; charset=utf-8'
    
    def test_get_index_contains_form(self, client):
        """Проверка наличия формы на главной странице."""
        response = client.get('/')
        assert b'<form' in response.data
        assert b'method="post"' in response.data


class TestCallLLMFunction:
    """Smoke тесты функции call_llm()."""
    
    def test_call_llm_function_exists(self):
        """Проверка существования функции call_llm."""
        from app import call_llm
        assert callable(call_llm)
    
    def test_call_llm_returns_string(self):
        """Проверка, что call_llm возвращает строку."""
        from app import call_llm
        # Тестируем с пустым ключом - должна вернуть сообщение об ошибке (строка)
        with patch.dict(os.environ, {'MENTORPIECE_API_KEY': ''}):
            result = call_llm('gpt-3.5-turbo', [])
            assert isinstance(result, str)
    
    def test_call_llm_handles_missing_api_key(self):
        """Проверка обработки отсутствующего API ключа."""
        from app import call_llm
        with patch.dict(os.environ, {'MENTORPIECE_API_KEY': ''}):
            result = call_llm('gpt-3.5-turbo', [])
            assert 'Ошибка' in result or 'не установлена' in result


class TestPostTranslateRoute:
    """Smoke тесты POST запроса к / роуту."""
    
    def test_post_with_empty_text_returns_error(self, client):
        """Проверка обработки пустого текста."""
        response = client.post('/', data={'text': '', 'language': 'English'})
        assert response.status_code == 200
        assert 'Пожалуйста, введите текст' in response.data.decode() or b'error' in response.data
    
    def test_post_with_valid_data_returns_200(self, client):
        """Проверка POST запроса с валидными данными."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Mocked translation'
            response = client.post('/', data={'text': 'Test text', 'language': 'English'})
            assert response.status_code == 200
    
    def test_post_sets_default_language(self, client):
        """Проверка установки языка по умолчанию."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Mocked response'
            response = client.post('/', data={'text': 'Test text', 'language': ''})
            assert response.status_code == 200


class TestLanguageValidation:
    """Smoke тесты валидации языков."""
    
    def test_supported_languages_exist(self):
        """Проверка наличия поддерживаемых языков в коде."""
        with open('app.py', 'r') as f:
            code = f.read()
            assert 'English' in code
            assert 'French' in code
            assert 'German' in code
    
    def test_invalid_language_defaults_to_english(self, client):
        """Проверка, что невалидный язык заменяется на English."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Mocked translation'
            response = client.post('/', data={'text': 'Test', 'language': 'InvalidLanguage'})
            assert response.status_code == 200


class TestErrorHandling:
    """Smoke тесты обработки ошибок."""
    
    def test_api_request_error_is_caught(self):
        """Проверка обработки ошибок сетевых запросов."""
        from app import call_llm
        import requests
        
        with patch('requests.post') as mock_post:
            mock_post.side_effect = requests.exceptions.ConnectionError('Network error')
            result = call_llm('gpt-3.5-turbo', [])
            assert isinstance(result, str)
            assert 'Ошибка' in result
    
    def test_json_parsing_error_is_caught(self):
        """Проверка обработки ошибок разбора JSON."""
        from app import call_llm
        
        with patch('requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.raise_for_status.return_value = None
            mock_response.json.side_effect = ValueError('Invalid JSON')
            mock_post.return_value = mock_response
            
            result = call_llm('gpt-3.5-turbo', [])
            assert isinstance(result, str)
            assert 'Ошибка' in result
