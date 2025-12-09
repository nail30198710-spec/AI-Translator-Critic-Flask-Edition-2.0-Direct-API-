import importlib
import importlib.util
import os
import sys
import types
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest


"""
Unit tests for `app.py` (pytest).

Роль: QA Automation Lead — тестируем логику вызова внешнего AI API.

Подход:
- Все вызовы к внешнему API мокаются (patch на `app.requests.post`).
- Тесты покрывают позитивный сценарий, поведение при ошибке сети/API,
  и проверку загрузки значения `API_BASE` из окружения.

Файловая структура:
tests/unit/test_app.py

Примечание для начинающих QA:
- Запуск тестов: в корне проекта выполните `pytest -q`.
- Используем `unittest.mock.patch` для замены реальных HTTP вызовов на фейковые ответы.
"""


def _make_mock_response(status_code=200, json_data=None):
    """Вспомогательная функция: создаёт объект, похожий на requests.Response,
    с нужной реализацией `.json()` и `.raise_for_status()`.

    Мы используем MagicMock, потому что в тестах нам важно контролировать
    возвращаемые данные и поведение метода `raise_for_status`.
    """
    mock_resp = MagicMock()
    mock_resp.status_code = status_code
    mock_resp.json.return_value = json_data or {}
    # raise_for_status должен просто ничего не делать при status_code < 400
    if status_code >= 400:
        def raise_err():
            raise Exception(f"HTTP {status_code}")

        mock_resp.raise_for_status.side_effect = raise_err
    else:
        mock_resp.raise_for_status.return_value = None
    return mock_resp


def _load_app_module():
    """Helper: загружает `app.py` по файловому пути в тестовой среде.

    Перед импортом пытаемся импортировать real `flask`. Если он недоступен,
    создаём минимальный поддельный модуль `flask` в `sys.modules`, чтобы
    импорт `app.py` не падал при отсутствии внешних зависимостей.
    """
    project_root = Path(__file__).resolve().parents[2]
    app_path = project_root / "app.py"

    # Устанавливаем поддельный flask модуль если реального нет
    try:
        import flask  # noqa: F401
    except ModuleNotFoundError:
        fake_flask = types.ModuleType("flask")
        fake_flask.Flask = lambda *args, **kwargs: MagicMock()
        fake_flask.render_template = lambda *args, **kwargs: "<html/>"
        fake_flask.request = MagicMock()
        sys.modules["flask"] = fake_flask
    # Устанавливаем поддельный dotenv модуль если реального нет
    try:
        import dotenv  # noqa: F401
    except ModuleNotFoundError:
        fake_dotenv = types.ModuleType("dotenv")
        fake_dotenv.load_dotenv = lambda *args, **kwargs: None
        sys.modules["dotenv"] = fake_dotenv

    spec = importlib.util.spec_from_file_location("app", str(app_path))
    app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(app)
    return app


def test_call_llm_success_worker_and_judge():
    """Positive Test:

    - Замокаем `requests.post` так, чтобы когда модель в payload — 'gpt-3.5-turbo',
      API возвращал структуру с переводом.
    - Для 'gpt-4o' вернём структуру с критикой.
    - Проверим, что `call_llm` корректно извлекает текст из ответа.
    """

    def side_effect(url, headers=None, json=None, timeout=None):
        model = (json or {}).get("model", "")
        if model.startswith("gpt-3"):
            # Структура OpenAI-like: choices[0].message.content
            return _make_mock_response(json_data={
                "choices": [{"message": {"content": "Перевод: Привет мир"}}]
            })
        elif model.startswith("gpt-4"):
            return _make_mock_response(json_data={
                "choices": [{"message": {"content": "Критика: Оценка 8/10"}}]
            })
        # На всякий случай — пустая структура
        return _make_mock_response(json_data={})

    # Патчим `requests.post` до загрузки модуля, чтобы `app` импортировал requests с замоканным post.
    # Патчим requests.post и выполняем вызовы внутри контекста
    with patch("requests.post") as mock_post:
        mock_post.side_effect = side_effect
        app = _load_app_module()

        # вызываем перевод
        translate = app.call_llm("gpt-3.5-turbo", [{"role": "user", "content": "Hello"}])
        assert isinstance(translate, str)
        assert "Перевод:" in translate

        # вызываем критику
        critique = app.call_llm("gpt-4o", [{"role": "user", "content": "..."}])
        assert isinstance(critique, str)
        assert "Критика:" in critique


def test_api_base_from_env(monkeypatch):
    """Environment Test:

    Проверяем, что модуль читает `MENTORPIECE_API_BASE` из окружения при импорте.

    Подход: удаляем модуль из sys.modules (если он был импортирован ранее),
    устанавливаем env var, затем импортируем модуль заново и смотрим значение `API_BASE`.
    """

    monkeypatch.setenv("MENTORPIECE_API_BASE", "https://example.test/v1/custom-endpoint")

    # Импортируем модуль напрямую по пути (чтобы он прочитал env на момент импорта).
    mod = _load_app_module()
    assert getattr(mod, "API_BASE", None) == "https://example.test/v1/custom-endpoint"


def test_call_llm_handles_request_exception():
    """Error Handling Test:

    Симулируем исключение при вызове requests.post и проверяем,
    что `call_llm` возвращает сообщение об ошибке, а не падает с исключением.
    """
    # Патчим requests.post в модуле requests (используется внутри app)
    # Используем конкретный тип исключения из requests, чтобы оно было перехвачено
    # в блоке `except requests.exceptions.RequestException` внутри `call_llm`.
    import requests as _requests
    with patch("requests.post", side_effect=_requests.exceptions.RequestException("connection error")):
        app = _load_app_module()
        res = app.call_llm("gpt-3.5-turbo", [{"role": "user", "content": "Hello"}])
    assert isinstance(res, str)
    assert res.startswith("Ошибка запроса к API:")
