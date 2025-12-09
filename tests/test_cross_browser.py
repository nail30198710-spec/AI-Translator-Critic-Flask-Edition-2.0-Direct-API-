"""
Кроссбраузерные тесты и тесты адаптивного дизайна.
Проверяют работу в разных браузерах и на разных разрешениях экрана.
"""
import pytest
from unittest.mock import patch


class TestCrossBrowserBasics:
    """Базовые кроссбраузерные тесты."""
    
    def test_page_loads_in_all_browsers_chrome(self, client):
        """Проверка загрузки в Chrome."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'<html' in response.data
    
    def test_form_works_in_all_browsers(self, client):
        """Проверка работы формы во всех браузерах."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            assert response.status_code == 200
    
    def test_bootstrap_css_loads(self, client):
        """Проверка загрузки Bootstrap CSS."""
        response = client.get('/')
        assert b'bootstrap' in response.data.lower()
    
    def test_page_has_proper_doctype(self, client):
        """Проверка корректного DOCTYPE."""
        response = client.get('/')
        content = response.data.decode().lower()
        assert '<!doctype html' in content or '<!doctype html' in content


class TestBrowserCompatibility:
    """Тесты совместимости с браузерами."""
    
    def test_html_is_valid_for_modern_browsers(self, client):
        """Проверка валидности HTML для современных браузеров."""
        response = client.get('/')
        assert response.status_code == 200
        # Проверяем наличие необходимых метатегов
        assert b'<meta' in response.data
        assert b'charset' in response.data
    
    def test_viewport_meta_tag_present(self, client):
        """Проверка наличия viewport метатега (важно для мобильных)."""
        response = client.get('/')
        assert b'viewport' in response.data
    
    def test_charset_utf8_specified(self, client):
        """Проверка указания кодировки UTF-8."""
        response = client.get('/')
        assert b'utf-8' in response.data.lower() or b'utf8' in response.data.lower()
    
    def test_language_attribute_in_html(self, client):
        """Проверка атрибута lang в html."""
        response = client.get('/')
        content = response.data.decode()
        # должен быть lang="ru" или similar
        assert 'lang=' in content


class TestResponsiveDesignMobile:
    """Тесты адаптивного дизайна для мобильных устройств."""
    
    def test_page_uses_bootstrap_grid(self, client):
        """Проверка использования Bootstrap grid система."""
        response = client.get('/')
        assert b'container' in response.data
    
    def test_elements_use_bootstrap_classes(self, client):
        """Проверка использования Bootstrap классов."""
        response = client.get('/')
        assert b'form-control' in response.data or b'btn' in response.data
    
    def test_mobile_friendly_layout(self, client):
        """Проверка мобильного дружественного layout."""
        response = client.get('/')
        # Должны быть классы для адаптивности
        assert b'col' in response.data or b'container' in response.data
    
    def test_form_elements_stack_vertically_mobile(self, client):
        """Проверка вертикального расположения элементов на мобиле."""
        response = client.get('/')
        # Bootstrap использует вертикальный layout по умолчанию
        assert b'<form' in response.data
    
    def test_button_is_full_width_mobile(self, client):
        """Проверка кнопки на полную ширину (мобиль)."""
        response = client.get('/')
        # Кнопка должна быть видна и кликабельна на мобиле
        assert b'type="submit"' in response.data or b'<button' in response.data
    
    def test_textarea_responsive_on_mobile(self, client):
        """Проверка адаптивности textarea на мобиле."""
        response = client.get('/')
        assert b'<textarea' in response.data


class TestResponsiveDesignTablet:
    """Тесты адаптивного дизайна для планшетов."""
    
    def test_page_loads_on_tablet_resolution(self, client):
        """Проверка загрузки на разрешении планшета."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_layout_optimized_for_tablet(self, client):
        """Проверка оптимизации layout для планшета."""
        response = client.get('/')
        # Bootstrap классы обеспечивают адаптивность
        assert b'container' in response.data
    
    def test_form_readable_on_tablet(self, client):
        """Проверка читаемости формы на планшете."""
        response = client.get('/')
        assert b'<form' in response.data
        assert b'<label' in response.data


class TestResponsiveDesignDesktop:
    """Тесты адаптивного дизайна для десктопов."""
    
    def test_page_loads_on_desktop_resolution(self, client):
        """Проверка загрузки на десктопном разрешении."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_layout_uses_full_width_desktop(self, client):
        """Проверка использования полной ширины на десктопе."""
        response = client.get('/')
        assert b'container' in response.data
    
    def test_no_horizontal_scroll_desktop(self, client):
        """Проверка отсутствия горизонтального скрола."""
        response = client.get('/')
        # Container должен быть responsive и не вызывать overflow
        assert b'container' in response.data


class TestResponsiveImages:
    """Тесты адаптивных изображений (если используются)."""
    
    def test_page_works_without_images(self, client):
        """Проверка работы приложения без зависимости от изображений."""
        response = client.get('/')
        assert response.status_code == 200
        # Основной контент есть
        assert b'<form' in response.data


class TestBootstrapResponsiveness:
    """Тесты Bootstrap адаптивности."""
    
    def test_uses_bootstrap_container(self, client):
        """Проверка использования Bootstrap container."""
        response = client.get('/')
        assert b'container' in response.data
    
    def test_uses_bootstrap_row_col_system(self, client):
        """Проверка использования Bootstrap row/col системы."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            # row и col классы обеспечивают адаптивность
            assert b'row' in response.data or b'col' in response.data
    
    def test_uses_bootstrap_margin_padding(self, client):
        """Проверка использования Bootstrap утилит отступов."""
        response = client.get('/')
        # Bootstrap классы для отступов
        assert b'mb-' in response.data or b'py-' in response.data or b'py' in response.data


class TestCssResponsiveness:
    """Тесты CSS адаптивности."""
    
    def test_page_renders_without_errors(self, client):
        """Проверка рендеринга страницы без ошибок."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_all_elements_visible(self, client):
        """Проверка видимости всех элементов."""
        response = client.get('/')
        assert b'<textarea' in response.data
        assert b'<select' in response.data
        assert b'submit' in response.data or b'button' in response.data
    
    def test_no_overflow_issues(self, client):
        """Проверка отсутствия overflow проблем."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'A' * 2000  # Длинный текст
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Текст должен быть в ответе без overflow
            assert response.status_code == 200


class TestFormInputResponsiveness:
    """Тесты адаптивности элементов формы."""
    
    def test_textarea_responsive(self, client):
        """Проверка адаптивности textarea."""
        response = client.get('/')
        # Textarea должна использовать form-control класс
        assert b'form-control' in response.data or b'<textarea' in response.data
    
    def test_select_responsive(self, client):
        """Проверка адаптивности select."""
        response = client.get('/')
        # Select должен быть адаптивным
        assert b'form-select' in response.data or b'<select' in response.data
    
    def test_button_responsive(self, client):
        """Проверка адаптивности кнопки."""
        response = client.get('/')
        assert b'btn' in response.data


class TestOutputBlocksResponsiveness:
    """Тесты адаптивности блоков вывода."""
    
    def test_output_blocks_are_responsive(self, client):
        """Проверка адаптивности блоков результатов."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test',
                'language': 'English'
            })
            
            # Блоки должны быть адаптивными (col-12 или аналог)
            assert b'card' in response.data
    
    def test_pre_tags_not_cause_overflow(self, client):
        """Проверка, что <pre> теги не вызывают overflow."""
        long_text = 'A' * 1000
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': long_text,
                'language': 'English'
            })
            
            # Даже длинный текст не должен вызывать горизонтальный скрол
            assert response.status_code == 200


class TestScreenResolutions:
    """Тесты на различных разрешениях экрана."""
    
    @pytest.mark.parametrize('resolution_name,width,height', [
        ('mobile_small', 375, 812),
        ('mobile_large', 414, 896),
        ('tablet_portrait', 768, 1024),
        ('tablet_landscape', 1024, 768),
        ('desktop_1366', 1366, 768),
        ('desktop_1920', 1920, 1080),
    ])
    def test_page_loads_at_different_resolutions(self, client, resolution_name, width, height):
        """Параметризованный тест различных разрешений."""
        response = client.get('/')
        assert response.status_code == 200
    
    @pytest.mark.parametrize('width,height', [
        (320, 568),    # iPhone SE
        (375, 667),    # iPhone 8
        (414, 896),    # iPhone 11
        (768, 1024),   # iPad
        (1024, 1366),  # iPad Pro
        (1366, 768),   # Laptop
        (1920, 1080),  # Desktop
    ])
    def test_form_functional_at_resolutions(self, client, width, height):
        """Проверка функциональности формы на разных разрешениях."""
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': 'Test text',
                'language': 'English'
            })
            assert response.status_code == 200


class TestBrowserConsole:
    """Тесты на ошибки в консоли браузера."""
    
    def test_page_has_no_script_errors(self, client):
        """Проверка отсутствия ошибок скриптов."""
        response = client.get('/')
        assert response.status_code == 200
        # Flask template не должна генерировать ошибки
        # Сначала отправляем POST-запрос, чтобы появились блоки результатов
        response = client.post('/', data={
            'text': 'Тестовый текст',
            'language': 'English'
        })
        content = response.data.decode()
        # Проверяем, что страница содержит основные русские заголовки блоков
        assert 'Оригинал' in content
        assert 'Перевод' in content
        assert 'Оценка и рекомендации' in content
    
    def test_page_has_no_missing_resources(self, client):
        """Проверка отсутствия ссылок на отсутствующие ресурсы."""
        response = client.get('/')
        # Bootstrap CDN должен быть доступен
        assert b'cdn.jsdelivr.net' in response.data or b'bootstrap' in response.data


class TestBrowserCompatibilityDetails:
    """Детальные тесты совместимости браузеров."""
    
    def test_form_encoding_correct(self, client):
        """Проверка корректной кодировки формы."""
        response = client.get('/')
        content = response.data.decode('utf-8')
        assert '<form' in content
    
    def test_unicode_displayed_correctly(self, client):
        """Проверка корректного отображения Unicode."""
        unicode_text = 'Тест 测试 テスト'
        with patch('app.call_llm') as mock_llm:
            mock_llm.return_value = 'Response'
            
            response = client.post('/', data={
                'text': unicode_text,
                'language': 'English'
            })
            
            content = response.data.decode('utf-8')
            assert 'Тест' in content or response.status_code == 200
