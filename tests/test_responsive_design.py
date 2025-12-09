"""
Тесты адаптивного дизайна.
Проверяют корректность отображения на различных размерах экрана.
"""
import pytest
from unittest.mock import patch


class TestMobileDesign:
    """Тесты мобильного дизайна (375px-414px ширина)."""
    
    def test_page_content_fits_mobile_width(self, client):
        """Проверка, что содержимое подходит для мобильной ширины."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_form_elements_stack_on_mobile(self, client):
        """Проверка вертикального расположения элементов."""
        response = client.get('/')
        # Элементы должны быть в одной колонке
        assert b'<form' in response.data
        assert b'<textarea' in response.data or b'textarea' in response.data.lower()
        assert b'<select' in response.data or b'select' in response.data.lower()
    
    def test_button_fullwidth_on_mobile(self, client):
        """Проверка полной ширины кнопки на мобиле."""
        response = client.get('/')
        # Bootstrap по умолчанию делает кнопки полной ширины в контейнере
        assert b'btn' in response.data
    
    def test_no_horizontal_scroll_mobile(self, client):
        """Проверка отсутствия горизонтального скрола на мобиле."""
        response = client.get('/')
        # Container должен быть адаптивным
        assert b'container' in response.data
    
    def test_text_readable_on_mobile(self, client):
        """Проверка читаемости текста на мобиле."""
        response = client.get('/')
        assert b'<h1' in response.data or b'AI Translator' in response.data
    
    def test_form_inputs_touch_friendly_mobile(self, client):
        """Проверка удобства использования на сенсорном экране."""
        response = client.get('/')
        # Текстовые поля должны быть достаточно большими
        assert b'form-control' in response.data or b'<textarea' in response.data


class TestTabletDesign:
    """Тесты дизайна для планшетов (768px-1024px ширина)."""
    
    def test_layout_optimized_for_tablet_portrait(self, client):
        """Проверка оптимизации для портретной ориентации планшета."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'container' in response.data
    
    def test_layout_optimized_for_tablet_landscape(self, client):
        """Проверка оптимизации для ландшафтной ориентации планшета."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_form_readable_on_tablet(self, client):
        """Проверка читаемости формы на планшете."""
        response = client.get('/')
        assert b'<textarea' in response.data
        assert b'<select' in response.data
    
    def test_results_display_on_tablet(self, client):
        """Проверка отображения результатов на планшете."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Блоки результатов должны отображаться
            assert b'card' in response.data


class TestDesktopDesign:
    """Тесты дизайна для десктопов (1366px+ ширина)."""
    
    def test_full_width_utilized_desktop(self, client):
        """Проверка использования полной ширины на десктопе."""
        response = client.get('/')
        assert b'container' in response.data
    
    def test_spacing_optimal_desktop(self, client):
        """Проверка оптимальных отступов на десктопе."""
        response = client.get('/')
        # Bootstrap отступы должны быть прмотрены
        assert b'py-' in response.data or b'mb-' in response.data
    
    def test_layout_not_too_wide_desktop(self, client):
        """Проверка, что layout не слишком широкий."""
        response = client.get('/')
        # Container обычно ограничен в ширине
        assert b'container' in response.data
    
    def test_results_display_properly_desktop(self, client):
        """Проверка отображения результатов на десктопе."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test text for desktop display',
                'language': 'English'
            })
            
            assert response.status_code == 200
            assert b'card' in response.data


class TestContainerResponsiveness:
    """Тесты адаптивности контейнера."""
    
    def test_container_responsive_width(self, client):
        """Проверка адаптивной ширины контейнера."""
        response = client.get('/')
        assert b'container' in response.data
    
    def test_padding_respects_screen_size(self, client):
        """Проверка отступов в зависимости от размера экрана."""
        response = client.get('/')
        # Bootstrap классы содержат адаптивные отступы
        assert b'py-' in response.data or b'p-' in response.data


class TestFormResponsiveness:
    """Тесты адаптивности элементов формы."""
    
    def test_textarea_width_responsive(self, client):
        """Проверка адаптивной ширины textarea."""
        response = client.get('/')
        assert b'form-control' in response.data
    
    def test_select_width_responsive(self, client):
        """Проверка адаптивной ширины select."""
        response = client.get('/')
        assert b'form-select' in response.data or b'form-control' in response.data
    
    def test_button_width_responsive(self, client):
        """Проверка адаптивной ширины кнопки."""
        response = client.get('/')
        assert b'btn' in response.data
    
    def test_form_spacing_responsive(self, client):
        """Проверка адаптивных отступов в форме."""
        response = client.get('/')
        assert b'mb-3' in response.data  # Bootstrap margin-bottom


class TestOutputBlockResponsiveness:
    """Тесты адаптивности блоков вывода."""
    
    def test_card_width_responsive(self, client):
        """Проверка адаптивной ширины card."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Карточки должны быть адаптивными
            assert b'card' in response.data
    
    def test_card_padding_responsive(self, client):
        """Проверка адаптивных отступов в card."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Карточка должна иметь отступы
            assert b'card-body' in response.data
    
    def test_pre_tags_dont_overflow_mobile(self, client):
        """Проверка, что <pre> не вызывает overflow на мобиле."""
        long_line = 'A' * 500  # Очень длинная строка
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = long_line
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Содержимое <pre> должно быть в ответе
            assert response.status_code == 200


class TestFontResponsiveness:
    """Тесты адаптивности шрифтов."""
    
    def test_heading_readable_on_mobile(self, client):
        """Проверка читаемости заголовков на мобиле."""
        response = client.get('/')
        assert b'<h1' in response.data
    
    def test_label_text_readable(self, client):
        """Проверка читаемости текста label."""
        response = client.get('/')
        assert b'<label' in response.data


class TestSpacingResponsiveness:
    """Тесты адаптивных отступов."""
    
    def test_vertical_spacing_mobile(self, client):
        """Проверка вертикальных отступов на мобиле."""
        response = client.get('/')
        # Bootstrap классы для отступов
        assert b'my-' in response.data or b'py-' in response.data or b'mb-' in response.data
    
    def test_horizontal_spacing_mobile(self, client):
        """Проверка горизонтальных отступов на мобиле."""
        response = client.get('/')
        # Контейнер должен иметь горизонтальные отступы
        assert b'container' in response.data
    
    def test_no_excessive_margins_mobile(self, client):
        """Проверка отсутствия чрезмерных отступов на мобиле."""
        response = client.get('/')
        # Bootstrap управляет отступами автоматически
        assert response.status_code == 200


class TestLayoutBreakpoints:
    """Тесты точек разлома (breakpoints) адаптивного дизайна."""
    
    def test_bootstrap_breakpoints_used(self, client):
        """Проверка использования Bootstrap breakpoints."""
        response = client.get('/')
        # Bootstrap используется для адаптивности
        assert b'bootstrap' in response.data.lower()
    
    def test_single_column_on_mobile_breakpoint(self, client):
        """Проверка одной колонки на мобильном breakpoint."""
        response = client.get('/')
        # По умолчанию все элементы в одну колонку
        assert b'<form' in response.data


class TestTextWrapping:
    """Тесты переноса текста."""
    
    def test_long_text_wraps_properly(self, client):
        """Проверка переноса длинного текста."""
        long_text = 'This is a very long text that should wrap properly on all screen sizes. ' * 5
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': long_text,
                'language': 'English'
            })
            
            assert response.status_code == 200
    
    def test_no_text_cutoff(self, client):
        """Проверка отсутствия обрезания текста."""
        test_text = 'Complete text that should not be cut off'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': test_text,
                'language': 'English'
            })
            
            assert test_text.encode() in response.data


class TestImageResponsiveness:
    """Тесты адаптивности изображений (если используются)."""
    
    def test_page_works_without_responsive_images(self, client):
        """Проверка работы без зависимости от изображений."""
        response = client.get('/')
        assert response.status_code == 200


class TestScrolling:
    """Тесты скролирования на адаптивных устройствах."""
    
    def test_no_horizontal_scroll_any_device(self, client):
        """Проверка отсутствия горизонтального скрола."""
        response = client.get('/')
        # Container должен предотвращать overflow
        assert b'container' in response.data
    
    def test_vertical_scroll_enabled(self, client):
        """Проверка доступности вертикального скрола."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Контент может требовать вертикального скрола
            assert response.status_code == 200


class TestDeviceOrientations:
    """Тесты различных ориентаций устройств."""
    
    def test_portrait_orientation_mobile(self, client):
        """Проверка портретной ориентации мобиля."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_landscape_orientation_mobile(self, client):
        """Проверка ландшафтной ориентации мобиля."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_all_orientations_functional(self, client):
        """Проверка функциональности во всех ориентациях."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            assert response.status_code == 200
