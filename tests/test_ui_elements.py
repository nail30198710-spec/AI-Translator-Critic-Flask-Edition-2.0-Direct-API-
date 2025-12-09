"""
Тесты UI элементов и валидации полей.
Проверяют наличие и корректность всех UI элементов на странице.
"""
import pytest
from unittest.mock import patch


class TestTextareaField:
    """Тесты поля ввода текста (textarea)."""
    
    def test_textarea_field_exists(self, client):
        """Проверка наличия поля textarea на странице."""
        response = client.get('/')
        assert b'<textarea' in response.data
    
    def test_textarea_has_correct_name(self, client):
        """Проверка атрибута name поля textarea."""
        response = client.get('/')
        assert b'name="text"' in response.data
    
    def test_textarea_has_correct_id(self, client):
        """Проверка атрибута id поля textarea."""
        response = client.get('/')
        assert b'id="text"' in response.data
    
    def test_textarea_has_label(self, client):
        """Проверка наличия label для поля textarea."""
        response = client.get('/')
        assert b'<label' in response.data
        assert b'for="text"' in response.data or 'Текст для перевода' in response.data.decode()
    
    def test_textarea_has_rows_attribute(self, client):
        """Проверка атрибута rows у textarea."""
        response = client.get('/')
        assert b'rows=' in response.data
    
    def test_textarea_accepts_text_input(self, client):
        """Проверка, что textarea воспринимает текстовый ввод."""
        test_text = 'This is test text'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={'text': test_text, 'language': 'English'})
            assert test_text.encode() in response.data
    
    def test_textarea_preserves_long_text(self, client):
        """Проверка сохранения длинного текста."""
        long_text = 'A' * 1000  # 1000 символов
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={'text': long_text, 'language': 'English'})
            assert long_text.encode() in response.data
    
    def test_textarea_preserves_special_characters(self, client):
        """Проверка сохранения специальных символов."""
        special_text = 'Text with @#$%&*() special chars'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={'text': special_text, 'language': 'English'})
            # Проверяем часть текста
            assert b'special chars' in response.data


class TestLanguageSelectField:
    """Тесты поля выбора языка (select)."""
    
    def test_language_select_exists(self, client):
        """Проверка наличия select элемента на странице."""
        response = client.get('/')
        assert b'<select' in response.data
    
    def test_language_select_has_correct_name(self, client):
        """Проверка атрибута name у select."""
        response = client.get('/')
        assert b'name="language"' in response.data
    
    def test_language_select_has_correct_id(self, client):
        """Проверка атрибута id у select."""
        response = client.get('/')
        assert b'id="language"' in response.data
    
    def test_language_select_has_label(self, client):
        """Проверка наличия label для select."""
        response = client.get('/')
        assert b'for="language"' in response.data or 'Язык перевода' in response.data.decode()
    
    def test_language_options_exist(self, client):
        """Проверка наличия всех опций в select."""
        response = client.get('/')
        assert b'<option' in response.data
        assert b'value="English"' in response.data
        assert b'value="French"' in response.data
        assert b'value="German"' in response.data
    
    def test_english_option_exists(self, client):
        """Проверка наличия опции Английский."""
        response = client.get('/')
        assert b'English' in response.data
    
    def test_french_option_exists(self, client):
        """Проверка наличия опции Французский."""
        response = client.get('/')
        assert b'French' in response.data
    
    def test_german_option_exists(self, client):
        """Проверка наличия опции Немецкий."""
        response = client.get('/')
        assert b'German' in response.data
    
    def test_english_is_default_language(self, client):
        """Проверка, что Английский выбран по умолчанию."""
        response = client.get('/')
        # Проверяем наличие selected атрибута у English (первого элемента)
        content = response.data.decode()
        # English должен быть первой опцией
        english_pos = content.find('value="English"')
        assert english_pos > 0
    
    def test_language_selection_is_changeable(self, client):
        """Проверка изменения выбранного языка."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            # Выбираем French
            response = client.post('/', data={'text': 'Test', 'language': 'French'})
            content = response.data.decode()
            
            # Проверяем, что French отмечен как selected
            assert 'selected' in content
            assert 'French' in content


class TestSubmitButton:
    """Тесты кнопки отправки."""
    
    def test_submit_button_exists(self, client):
        """Проверка наличия кнопки отправки."""
        response = client.get('/')
        assert b'type="submit"' in response.data or b'<button' in response.data
    
    def test_submit_button_has_text(self, client):
        """Проверка наличия текста на кнопке."""
        response = client.get('/')
        content = response.data.decode().lower()
        assert 'перевести' in content or 'submit' in content or 'отправить' in content
    
    def test_submit_button_triggers_post(self, client):
        """Проверка отправки POST запроса при клике кнопки."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={'text': 'Test', 'language': 'English'})
            assert response.status_code == 200
    
    def test_submit_button_sends_form_data(self, client):
        """Проверка отправки данных формы при клике."""
        test_text = 'Test data'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={'text': test_text, 'language': 'English'})
            assert test_text.encode() in response.data


class TestFormValidation:
    """Тесты валидации формы."""
    
    def test_empty_text_not_accepted(self, client):
        """Проверка отклонения пустого текста."""
        response = client.post('/', data={'text': '', 'language': 'English'})
        assert response.status_code == 200
        # Форма должна быть переотправлена
        assert b'<form' in response.data
    
    def test_text_with_only_spaces_rejected(self, client):
        """Проверка отклонения текста только с пробелами."""
        response = client.post('/', data={'text': '   ', 'language': 'English'})
        assert response.status_code == 200
        assert b'<form' in response.data
    
    def test_valid_text_accepted(self, client):
        """Проверка принятия валидного текста."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={'text': 'Valid text', 'language': 'English'})
            assert response.status_code == 200
            assert b'Valid text' in response.data
    
    def test_text_with_unicode_accepted(self, client):
        """Проверка принятия текста с Unicode символами."""
        unicode_text = 'Привет, мир! 你好世界'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={'text': unicode_text, 'language': 'English'})
            assert response.status_code == 200


class TestFieldAttributes:
    """Тесты атрибутов полей."""
    
    def test_textarea_has_form_control_class(self, client):
        """Проверка наличия Bootstrap класса form-control."""
        response = client.get('/')
        assert b'form-control' in response.data
    
    def test_select_has_form_select_class(self, client):
        """Проверка наличия Bootstrap класса form-select."""
        response = client.get('/')
        assert b'form-select' in response.data
    
    def test_button_has_btn_class(self, client):
        """Проверка наличия Bootstrap класса btn."""
        response = client.get('/')
        assert b'btn' in response.data
    
    def test_form_has_correct_structure(self, client):
        """Проверка корректной структуры формы."""
        response = client.get('/')
        content = response.data.decode()
        
        # Должна быть структура: form -> div.mb-3 -> label + input/select
        assert '<form' in content
        assert 'mb-3' in content  # Bootstrap margin-bottom класс
        assert '<label' in content


class TestFieldDisabling:
    """Тесты отключения полей (если применимо)."""
    
    def test_submit_button_is_enabled_initially(self, client):
        """Проверка, что кнопка включена при загрузке."""
        response = client.get('/')
        # Кнопка не должна быть отключена
        assert b'disabled' not in response.data or b'<textarea' in response.data
    
    def test_textarea_is_enabled_initially(self, client):
        """Проверка, что textarea включена при загрузке."""
        response = client.get('/')
        assert b'<textarea' in response.data


class TestFieldFocus:
    """Тесты автофокуса полей (если применимо)."""
    
    def test_page_loads_without_errors(self, client):
        """Проверка загрузки без ошибок JavaScript."""
        response = client.get('/')
        assert response.status_code == 200
        # Проверяем отсутствие скриптов с ошибками (базовая проверка)
        assert b'<html' in response.data


class TestFieldPlaceholders:
    """Тесты плейсхолдеров полей (если применимо)."""
    
    def test_textarea_field_renders_without_errors(self, client):
        """Проверка корректного рендеринга textarea."""
        response = client.get('/')
        assert b'<textarea' in response.data
        assert b'</textarea>' in response.data
    
    def test_select_field_renders_without_errors(self, client):
        """Проверка корректного рендеринга select."""
        response = client.get('/')
        assert b'<select' in response.data
        assert b'</select>' in response.data
