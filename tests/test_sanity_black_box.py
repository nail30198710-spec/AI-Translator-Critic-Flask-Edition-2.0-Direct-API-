"""
Sanity тесты приложения (чёрный ящик).
Проверяют пользовательский опыт как чёрный ящик.
"""
import pytest
from unittest.mock import patch


class TestFormFieldsValidation:
    """Sanity тесты валидации полей формы (чёрный ящик)."""
    
    def test_text_field_is_required(self, client):
        """Проверка обязательности поля текста."""
        response = client.post('/', data={
            'text': '',
            'language': 'English'
        })
        assert response.status_code == 200
    
    def test_multiple_languages_available(self, client):
        """Проверка доступности всех языков."""
        response = client.get('/')
        content = response.data.decode()
        for lang in ['English', 'French', 'German']:
            assert lang in content
    
    def test_language_defaults_to_english(self, client):
        """Проверка языка по умолчанию."""
        response = client.get('/')
        # English должен быть первым или выбранным по умолчанию
        assert b'English' in response.data


class TestTranslationWorkflow:
    """Sanity тесты рабочего процесса перевода (чёрный ящик)."""
    
    def test_complete_translation_workflow(self, client):
        """Проверка полного процесса перевода."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = [
                'Bonjour le monde',  # перевод
                '9/10 - Отличный перевод'  # критика
            ]
            
            response = client.post('/', data={
                'text': 'Hello world',
                'language': 'French'
            })
            
            assert response.status_code == 200
            content = response.data.decode()
            assert 'Hello world' in content
            assert 'Bonjour le monde' in content
            assert '9/10' in content
    
    def test_translation_for_english(self, client):
        """Проверка перевода на английский."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['English translation', 'Critique']
            
            response = client.post('/', data={
                'text': 'Hola mundo',
                'language': 'English'
            })
            
            assert response.status_code == 200
            assert 'English translation' in response.data.decode()
    
    def test_translation_for_french(self, client):
        """Проверка перевода на французский."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Traduction française', 'Critique']
            
            response = client.post('/', data={
                'text': 'Hello',
                'language': 'French'
            })
            
            assert response.status_code == 200
            assert 'Traduction française' in response.data.decode()
    
    def test_translation_for_german(self, client):
        """Проверка перевода на немецкий."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Deutsche Übersetzung', 'Kritik']
            
            response = client.post('/', data={
                'text': 'Hello',
                'language': 'German'
            })
            
            assert response.status_code == 200
            assert 'Deutsche Übersetzung' in response.data.decode()


class TestResultsDisplay:
    """Sanity тесты отображения результатов (чёрный ящик)."""
    
    def test_original_text_displayed(self, client):
        """Проверка отображения исходного текста."""
        test_text = 'Original test text'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Result'
            
            response = client.post('/', data={
                'text': test_text,
                'language': 'English'
            })
            
            assert test_text in response.data.decode()
    
    def test_translation_displayed(self, client):
        """Проверка отображения перевода."""
        translation_text = 'Translated result'
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = [translation_text, 'Critique']
            
            response = client.post('/', data={
                'text': 'Original',
                'language': 'French'
            })
            
            assert translation_text in response.data.decode()
    
    def test_critique_displayed(self, client):
        """Проверка отображения критики."""
        critique_text = 'Оценка: 8/10 - Хороший перевод'
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', critique_text]
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            assert critique_text in response.data.decode()
    
    def test_all_three_blocks_displayed_together(self, client):
        """Проверка отображения всех трёх блоков вместе."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', 'Critique']
            
            response = client.post('/', data={
                'text': 'Test text',
                'language': 'English'
            })
            
            # Должны быть все три блока: оригинал, перевод, критика
            content = response.data.decode()
            assert 'Test text' in content
            assert 'Translation' in content
            assert 'Critique' in content


class TestFormPersistence:
    """Sanity тесты сохранения данных формы (чёрный ящик)."""
    
    def test_text_preserved_after_submission(self, client):
        """Проверка сохранения текста в поле после отправки."""
        test_text = 'Text to preserve'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': test_text,
                'language': 'English'
            })
            
            # Текст должен быть в поле ввода
            assert test_text in response.data.decode()
    
    def test_language_preserved_after_submission(self, client):
        """Проверка сохранения языка после отправки."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'German'
            })
            
            # Выбранный язык должен быть отмечен selected
            content = response.data.decode()
            assert 'German' in content
            assert 'selected' in content


class TestErrorMessagesDisplay:
    """Sanity тесты отображения сообщений об ошибках (чёрный ящик)."""
    
    def test_error_message_on_empty_text(self, client):
        """Проверка сообщения об ошибке при пустом тексте."""
        response = client.post('/', data={
            'text': '',
            'language': 'English'
        })
        
        assert response.status_code == 200
        # Форма должна быть загружена снова
        assert '<form' in response.data.decode()
    
    def test_form_available_after_error(self, client):
        """Проверка доступности формы после ошибки."""
        response = client.post('/', data={
            'text': '',
            'language': 'English'
        })
        
        # Форма должна быть доступна для повторной попытки
        content = response.data.decode()
        assert '<textarea' in content or 'textarea' in content.lower()
        assert '<select' in content or 'select' in content.lower()


class TestMultipleLanguageScenarios:
    """Sanity тесты сценариев с разными языками (чёрный ящик)."""
    
    @pytest.mark.parametrize('language,test_text', [
        ('English', 'Hola mundo'),
        ('French', 'Hello world'),
        ('German', 'Bonjour'),
    ])
    def test_all_languages_work(self, client, language, test_text):
        """Параметризованный тест всех языков."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = [f'Translation for {language}', 'Critique']
            
            response = client.post('/', data={
                'text': test_text,
                'language': language
            })
            
            assert response.status_code == 200
            assert f'Translation for {language}' in response.data.decode()


class TestUserJourney:
    """Sanity тесты пути пользователя (чёрный ящик)."""
    
    def test_user_journey_start_to_finish(self, client):
        """Полный путь пользователя: открыть -> заполнить -> отправить -> результат."""
        # Шаг 1: открыть страницу
        response = client.get('/')
        assert response.status_code == 200
        assert '<form' in response.data.decode()
        
        # Шаг 2: отправить форму с данными
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translated text', 'Good translation']
            
            response = client.post('/', data={
                'text': 'User text',
                'language': 'French'
            })
            
            # Шаг 3: проверить результаты
            assert response.status_code == 200
            content = response.data.decode()
            assert 'User text' in content
            assert 'Translated text' in content
            assert 'Good translation' in content
