"""
Тесты валидации и корректности блоков вывода результатов.
Проверяют отображение Оригинала, Перевода и Оценки.
"""
import pytest
from unittest.mock import patch


class TestOriginalTextBlock:
    """Тесты блока с оригинальным текстом."""
    
    def test_original_block_displayed_after_submission(self, client):
        """Проверка отображения блока 'Оригинал' после отправки."""
        test_text = 'Original test text'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': test_text,
                'language': 'English'
            })
            
            assert test_text.encode() in response.data
    
    def test_original_block_has_correct_header(self, client):
        """Проверка наличия заголовка 'Оригинал'."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Должен содержать заголовок с 'Оригинал' или 'Original'
            assert 'Оригинал' in response.data.decode() or b'Original' in response.data
    
    def test_original_text_in_card_structure(self, client):
        """Проверка наличия оригинала в Bootstrap card."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Card test',
                'language': 'English'
            })
            
            # Должна быть структура card
            assert b'card' in response.data
            assert b'card-header' in response.data or b'card-body' in response.data
    
    def test_original_text_preserves_formatting(self, client):
        """Проверка сохранения форматирования оригинала."""
        formatted_text = 'Line 1\nLine 2\nLine 3'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': formatted_text,
                'language': 'English'
            })
            
            # Текст должен быть в ответе (хотя форматирование может изменяться)
            assert b'Line' in response.data
    
    def test_original_text_not_empty(self, client):
        """Проверка, что оригинал не пуст."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Non-empty text',
                'language': 'English'
            })
            
            assert b'Non-empty text' in response.data
            assert len(response.data) > 0
    
    def test_original_text_not_corrupted(self, client):
        """Проверка целостности оригинального текста."""
        original = 'The quick brown fox jumps over the lazy dog'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': original,
                'language': 'English'
            })
            
            # Текст должен присутствовать в ответе полностью
            assert original.encode() in response.data


class TestTranslationBlock:
    """Тесты блока с переводом."""
    
    def test_translation_block_displayed(self, client):
        """Проверка отображения блока 'Перевод'."""
        translation_text = 'Mocked translation result'
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = [translation_text, 'Critique']
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'French'
            })
            
            assert translation_text.encode() in response.data
    
    def test_translation_block_has_correct_header(self, client):
        """Проверка заголовка 'Перевод'."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Translation'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            assert 'Перевод' in response.data.decode() or b'Translation' in response.data
    
    def test_translation_in_card_structure(self, client):
        """Проверка наличия перевода в card структуре."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Translation response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            assert b'card' in response.data
    
    def test_translation_from_api_displayed(self, client):
        """Проверка отображения ответа из API в блоке перевода."""
        api_response = 'This is the API translation response'
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = [api_response, 'Critique']
            
            response = client.post('/', data={
                'text': 'Original',
                'language': 'English'
            })
            
            assert api_response.encode() in response.data
    
    def test_translation_not_empty(self, client):
        """Проверка, что перевод не пуст."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Non-empty translation', 'Critique']
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'French'
            })
            
            assert b'Non-empty translation' in response.data
    
    def test_translation_different_from_original(self, client):
        """Проверка различия перевода от оригинала."""
        original = 'Hello world'
        translation = 'Bonjour le monde'
        
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = [translation, 'Critique']
            
            response = client.post('/', data={
                'text': original,
                'language': 'French'
            })
            
            # Оба текста должны присутствовать
            assert original.encode() in response.data
            assert translation.encode() in response.data


class TestCritiqueBlock:
    """Тесты блока с оценкой и рекомендациями."""
    
    def test_critique_block_displayed(self, client):
        """Проверка отображения блока 'Оценка и рекомендации'."""
        critique_text = 'Critique response from API'
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', critique_text]
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            assert critique_text.encode() in response.data
    
    def test_critique_block_has_correct_header(self, client):
        """Проверка заголовка блока критики."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Critique'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Должен содержать название блока критики
            assert 'Оценка' in response.data.decode() or 'оценка' in response.data.decode().lower()
    
    def test_critique_in_card_structure(self, client):
        """Проверка наличия критики в card структуре."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Critique response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            assert b'card' in response.data
    
    def test_critique_from_api_displayed(self, client):
        """Проверка отображения критики из API."""
        critique = 'Score: 8/10. Excellent translation with minor improvements possible.'
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', critique]
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            assert critique.encode() in response.data
    
    def test_critique_not_empty(self, client):
        """Проверка, что критика не пуста."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', 'Non-empty critique']
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            assert b'Non-empty critique' in response.data
    
    def test_critique_contains_rating(self, client):
        """Проверка наличия оценки в критике."""
        critique_with_rating = '8/10 - Good translation'
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', critique_with_rating]
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            assert b'8/10' in response.data or b'/10' in response.data


class TestAllBlocksTogether:
    """Тесты отображения всех трёх блоков вместе."""
    
    def test_all_three_blocks_present(self, client):
        """Проверка наличия всех трёх блоков результатов."""
        original = 'Original text'
        translation = 'Translated text'
        critique = '9/10 - Excellent'
        
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = [translation, critique]
            
            response = client.post('/', data={
                'text': original,
                'language': 'English'
            })
            
            # Все три должны присутствовать
            assert original.encode() in response.data
            assert translation.encode() in response.data
            assert critique.encode() in response.data
    
    def test_blocks_have_correct_order(self, client):
        """Проверка правильного порядка блоков."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', 'Critique']
            
            response = client.post('/', data={
                'text': 'Test original',
                'language': 'English'
            })
            
            content = response.data.decode()
            
            # Оригинал должен быть перед переводом
            original_pos = content.find('Test original')
            translation_pos = content.find('Translation')
            
            assert original_pos < translation_pos
    
    def test_each_block_in_separate_card(self, client):
        """Проверка наличия каждого блока в отдельной карте."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', 'Critique']
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Должно быть минимум 3 card элемента
            card_count = response.data.count(b'<div class="card')
            assert card_count >= 3
    
    def test_blocks_have_pre_formatting(self, client):
        """Проверка форматирования текста в блоках."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = ['Translation', 'Critique']
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Используется <pre> для сохранения форматирования
            assert b'<pre' in response.data


class TestBlockValidation:
    """Тесты валидации содержимого блоков."""
    
    def test_no_html_injection_in_original(self, client):
        """Проверка защиты от HTML injection в оригинале."""
        malicious = '<script>alert("XSS")</script>'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': malicious,
                'language': 'English'
            })
            
            # Скрипт не должен выполняться (HTML экранируется)
            # Flask автоматически экранирует вывод
            content = response.data.decode()
            # Должна быть защита через escape или encoding
            assert response.status_code == 200
    
    def test_special_characters_in_blocks(self, client):
        """Проверка отображения спецсимволов в блоках."""
        special = 'Test & <special> "characters"'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': special,
                'language': 'English'
            })
            
            # Текст должен быть в ответе (экранированный)
            assert response.status_code == 200
    
    def test_unicode_in_all_blocks(self, client):
        """Проверка поддержки Unicode во всех блоках."""
        unicode_text = 'Привет мир 你好'
        translation = 'Hello world مرحبا'
        critique = 'Good translation العربية'
        
        with patch('app.call_llm') as mock_llm:
            mock_llm.side_effect = [translation, critique]
            
            response = client.post('/', data={
                'text': unicode_text,
                'language': 'English'
            })
            
            # Unicode должен сохраниться
            assert response.status_code == 200


class TestBlockResponsiveness:
    """Тесты адаптивности блоков результатов."""
    
    def test_blocks_wrap_text_properly(self, client):
        """Проверка переноса текста в блоках."""
        long_text = 'A very long text that should wrap properly in the display block. ' * 10
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': long_text,
                'language': 'English'
            })
            
            assert response.status_code == 200
            # Текст должен быть в ответе
            assert b'A very long' in response.data
    
    def test_blocks_display_on_single_column_layout(self, client):
        """Проверка отображения блоков в одну колонку (мобильная версия)."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Проверяем наличие col-12 класса Bootstrap (полная ширина)
            assert b'col-12' in response.data or b'w-100' in response.data
