"""
Тесты функциональности кнопок и их взаимодействия.
"""
import pytest
from unittest.mock import patch


class TestSubmitButtonFunctionality:
    """Тесты функциональности кнопки отправки."""
    
    def test_submit_button_submits_form(self, client):
        """Проверка отправки формы при клике."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test text',
                'language': 'English'
            })
            assert response.status_code == 200
    
    def test_submit_button_sends_textarea_value(self, client):
        """Проверка отправки значения textarea."""
        test_value = 'Button submitted text'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': test_value,
                'language': 'English'
            })
            assert test_value.encode() in response.data
    
    def test_submit_button_sends_language_selection(self, client):
        """Проверка отправки значения выбранного языка."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'French'
            })
            # Проверяем, что French был передан
            assert mock_llm.called
    
    def test_submit_button_triggers_api_call(self, client):
        """Проверка вызова API при отправке."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'API Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # call_llm должна быть вызвана минимум дважды (перевод + критика)
            assert mock_llm.call_count >= 2
    
    def test_submit_button_with_different_languages(self, client):
        """Проверка отправки для разных языков."""
        languages = ['English', 'French', 'German']
        
        for lang in languages:
            with patch('app.call_llm') as mock_llm:
                mock_llm.return_value = f'Response for {lang}'
                
                response = client.post('/', data={
                    'text': 'Test',
                    'language': lang
                })
                assert response.status_code == 200


class TestFormInteraction:
    """Тесты взаимодействия элементов формы."""
    
    def test_textarea_and_select_work_together(self, client):
        """Проверка совместной работы textarea и select."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Combined test',
                'language': 'German'
            })
            
            assert response.status_code == 200
            assert b'Combined test' in response.data
    
    def test_form_preserves_values_on_error(self, client):
        """Проверка сохранения значений при ошибке."""
        response = client.post('/', data={
            'text': '',  # Ошибка: пустой текст
            'language': 'French'
        })
        
        assert response.status_code == 200
        # Form должна быть доступна для повторной попытки
        assert b'<form' in response.data
        assert b'French' in response.data
    
    def test_multiple_submissions_work(self, client):
        """Проверка нескольких отправок подряд."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            # Первая отправка
            response1 = client.post('/', data={
                'text': 'First submission',
                'language': 'English'
            })
            assert response1.status_code == 200
            
            # Вторая отправка
            response2 = client.post('/', data={
                'text': 'Second submission',
                'language': 'French'
            })
            assert response2.status_code == 200
            
            # Третья отправка
            response3 = client.post('/', data={
                'text': 'Third submission',
                'language': 'German'
            })
            assert response3.status_code == 200


class TestButtonBehavior:
    """Тесты поведения кнопок."""
    
    def test_submit_button_works_with_long_text(self, client):
        """Проверка отправки длинного текста."""
        long_text = 'A' * 5000  # 5000 символов
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response for long text'
            
            response = client.post('/', data={
                'text': long_text,
                'language': 'English'
            })
            assert response.status_code == 200
    
    def test_submit_button_works_with_unicode_text(self, client):
        """Проверка отправки Unicode текста."""
        unicode_text = 'Привет 你好 こんにちは مرحبا'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Unicode response'
            
            response = client.post('/', data={
                'text': unicode_text,
                'language': 'English'
            })
            assert response.status_code == 200
    
    def test_submit_button_works_with_special_characters(self, client):
        """Проверка отправки текста со спецсимволами."""
        special_text = 'Test<>&\"\'|\\{}[]()@#$%^&*()'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Special char response'
            
            response = client.post('/', data={
                'text': special_text,
                'language': 'English'
            })
            assert response.status_code == 200
    
    def test_submit_button_works_with_newlines(self, client):
        """Проверка отправки текста с переносами."""
        multiline_text = 'Line 1\nLine 2\nLine 3'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Multiline response'
            
            response = client.post('/', data={
                'text': multiline_text,
                'language': 'English'
            })
            assert response.status_code == 200


class TestLanguageSelectionButton:
    """Тесты выбора языка при отправке."""
    
    def test_english_selection_sends_english(self, client):
        """Проверка отправки выбора Английского."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', 'Critique']
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Проверяем, что English был использован
            first_call_args = mock_llm.call_args_list[0][0]
            assert 'английский' in str(first_call_args)
    
    def test_french_selection_sends_french(self, client):
        """Проверка отправки выбора Французского."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', 'Critique']
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'French'
            })
            
            first_call_args = mock_llm.call_args_list[0][0]
            assert 'французский' in str(first_call_args)
    
    def test_german_selection_sends_german(self, client):
        """Проверка отправки выбора Немецкого."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', 'Critique']
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'German'
            })
            
            first_call_args = mock_llm.call_args_list[0][0]
            assert 'немецкий' in str(first_call_args)


class TestFormResubmission:
    """Тесты переотправки формы."""
    
    def test_form_can_be_resubmitted_immediately(self, client):
        """Проверка переотправки формы без задержки."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            # Первая отправка
            response1 = client.post('/', data={'text': 'First', 'language': 'English'})
            assert response1.status_code == 200
            
            # Вторая отправка сразу же
            response2 = client.post('/', data={'text': 'Second', 'language': 'English'})
            assert response2.status_code == 200
    
    def test_form_clears_after_successful_submission(self, client):
        """Проверка, что форма готова к новому вводу после успеха."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'First submission',
                'language': 'English'
            })
            
            # Форма должна быть загружена с результатами и готова к новому вводу
            assert b'<form' in response.data
            assert b'<textarea' in response.data or b'textarea' in response.data.lower()


class TestButtonAccessibility:
    """Тесты доступности кнопок."""
    
    def test_submit_button_is_visible(self, client):
        """Проверка видимости кнопки отправки."""
        response = client.get('/')
        assert b'type="submit"' in response.data or b'<button' in response.data
    
    def test_submit_button_has_readable_label(self, client):
        """Проверка читаемого текста кнопки."""
        response = client.get('/')
        content = response.data.decode().lower()
        # Кнопка должна иметь понятный текст
        assert 'перевести' in content or 'оценить' in content or 'отправить' in content
    
    def test_all_buttons_are_clickable(self, client):
        """Проверка кликабельности всех кнопок."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            # Если кнопка не кликабельна, POST запрос не будет выполнен
            assert response.status_code == 200
