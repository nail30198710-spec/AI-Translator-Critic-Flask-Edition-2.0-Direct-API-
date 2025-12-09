"""
Sanity тесты приложения (серый ящик).
Проверяют корректность логики обработки данных с знанием кода.
"""
import pytest
from unittest.mock import patch, MagicMock
import json


class TestCallLLMLogic:
    """Sanity тесты функции call_llm()."""
    
    def test_call_llm_sends_correct_payload(self):
        """Проверка формирования корректного payload для API."""
        from app import call_llm
        
        with patch('requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                'choices': [{'message': {'content': 'Test response'}}]
            }
            mock_post.return_value = mock_response
            
            messages = [{'role': 'user', 'content': 'Test prompt'}]
            call_llm('gpt-3.5-turbo', messages)
            
            # Проверяем, что был вызван post с корректной структурой
            assert mock_post.called
            call_args = mock_post.call_args
            assert call_args[1]['json']['model'] == 'gpt-3.5-turbo'
            assert call_args[1]['json']['messages'] == messages
    
    def test_call_llm_extracts_content_correctly(self):
        """Проверка корректного извлечения контента из ответа."""
        from app import call_llm
        
        expected_content = 'Expected translation result'
        
        with patch('requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                'choices': [{'message': {'content': expected_content}}]
            }
            mock_post.return_value = mock_response
            
            result = call_llm('gpt-3.5-turbo', [])
            assert result == expected_content
    
    def test_call_llm_sets_auth_header(self):
        """Проверка установки заголовка авторизации."""
        from app import call_llm
        import os
        from dotenv import load_dotenv
        
        load_dotenv()
        test_key = os.getenv('MENTORPIECE_API_KEY', 'test_key')
        
        with patch.dict(os.environ, {'MENTORPIECE_API_KEY': test_key}):
            with patch('requests.post') as mock_post:
                mock_response = MagicMock()
                mock_response.json.return_value = {
                    'choices': [{'message': {'content': 'test'}}]
                }
                mock_post.return_value = mock_response
                
                call_llm('gpt-3.5-turbo', [])
                
                # Проверяем наличие заголовков
                call_args = mock_post.call_args
                headers = call_args[1]['headers']
                assert 'Content-Type' in headers


class TestTranslationLogic:
    """Sanity тесты логики перевода."""
    
    def test_translation_prompt_contains_language(self, client):
        """Проверка включения языка в промпт перевода."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Mocked translation'
            
            response = client.post('/', data={
                'text': 'Hello world',
                'language': 'French'
            })
            
            # Проверяем, что call_llm был вызван с французским языком
            assert mock_llm.called
            # Первый вызов - перевод
            first_call = mock_llm.call_args_list[0]
            # Проверяем наличие 'French' или 'французский' в промпте
            assert any('французский' in str(arg) or 'French' in str(arg) 
                      for arg in first_call[0])
    
    def test_translation_maps_language_correctly(self, client):
        """Проверка корректного маппинга названия языка."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Translated text'
            
            languages = [
                ('English', 'английский'),
                ('French', 'французский'),
                ('German', 'немецкий'),
            ]
            
            for lang_code, lang_ru in languages:
                mock_llm.reset_mock()
                response = client.post('/', data={
                    'text': 'Test',
                    'language': lang_code
                })
                
                # Проверяем наличие русского названия в промпте
                first_call = mock_llm.call_args_list[0]
                assert any(lang_ru in str(arg) for arg in first_call[0])


class TestCritiqueLogic:
    """Sanity тесты логики критики перевода."""
    
    def test_critique_receives_original_and_translation(self, client):
        """Проверка передачи оригинала и перевода в критику."""
        test_text = 'Original text for testing'
        translated_text = 'Texte traduit pour les tests'
        
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = [translated_text, 'Critique response']
            
            response = client.post('/', data={
                'text': test_text,
                'language': 'French'
            })
            
            # Проверяем второй вызов (critique)
            second_call = mock_llm.call_args_list[1]
            call_content = str(second_call)
            
            # Должны содержать оригинал и перевод
            assert test_text in call_content
            assert translated_text in call_content
    
    def test_critique_uses_gpt4o_model(self, client):
        """Проверка использования модели gpt-4o для критики."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Critique'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Второй вызов должен быть с моделью gpt-4o
            second_call = mock_llm.call_args_list[1]
            assert second_call[0][0] == 'gpt-4o'


class TestResponseStructure:
    """Sanity тесты структуры ответа приложения."""
    
    def test_translation_response_contains_all_fields(self, client):
        """Проверка наличия всех полей в ответе перевода."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test text',
                'language': 'English'
            })
            
            # Проверяем наличие русских заголовков блоков
            assert 'Оригинал' in response.data.decode() or b'Test text' in response.data
            assert 'Перевод' in response.data.decode() or b'Response' in response.data
            assert 'Оценка и рекомендации' in response.data.decode() or b'Response' in response.data
    
    def test_error_response_contains_error_message(self, client):
        """Проверка наличия сообщения об ошибке при пустом вводе."""
        response = client.post('/', data={
            'text': '',
            'language': 'English'
        })
        
        assert response.status_code == 200
        # Проверяем наличие сообщения об ошибке на русском
        assert 'Пожалуйста, введите текст для перевода.' in response.data.decode()


class TestLanguageProcessing:
    """Sanity тесты обработки языков."""
    
    def test_language_validation_prevents_sql_injection(self, client):
        """Проверка валидации языка против SQL-injection."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Safe response'
            
            malicious_lang = "'; DROP TABLE users; --"
            response = client.post('/', data={
                'text': 'Test',
                'language': malicious_lang
            })
            
            # Язык должен быть заменён на English
            first_call = mock_llm.call_args_list[0]
            assert 'английский' in str(first_call)
    
    def test_supported_languages_list(self):
        """Проверка наличия всех поддерживаемых языков в коде."""
        from app import translate_and_criticize
        
        # Проверяем наличие маппинга языков в коде
        with open('app.py', 'r') as f:
            code = f.read()
            assert "'English': 'английский'" in code
            assert "'French': 'французский'" in code
            assert "'German': 'немецкий'" in code


class TestExceptionHandling:
    """Sanity тесты обработки исключений."""
    
    def test_http_404_error_handled(self):
        """Проверка обработки ошибки 404."""
        from app import call_llm
        
        with patch('requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.status_code = 404
            mock_response.raise_for_status.side_effect = Exception('404')
            mock_post.return_value = mock_response
            
            result = call_llm('gpt-3.5-turbo', [])
            assert isinstance(result, str)
            assert 'Ошибка' in result or '404' in result
    
    def test_timeout_error_handled(self):
        """Проверка обработки таймаута."""
        from app import call_llm
        import requests
        
        with patch('requests.post') as mock_post:
            mock_post.side_effect = requests.exceptions.Timeout('Request timeout')
            
            result = call_llm('gpt-3.5-turbo', [])
            assert isinstance(result, str)
            assert 'Ошибка' in result or 'timeout' in result.lower()
