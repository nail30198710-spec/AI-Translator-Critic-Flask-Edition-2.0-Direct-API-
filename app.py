import os
import requests
from flask import Flask, render_template, request
from dotenv import load_dotenv

# Загружает переменные окружения из файла .env (если он есть).
load_dotenv()

# Базовый URL API. По умолчанию указываем путь, совместимый с Chat-completions
# Многие провайдеры ожидают путь вида `/v1/chat/completions` или `/v1/responses`.
# Позволяем переопределить через переменную окружения `MENTORPIECE_API_BASE`.
API_BASE = os.getenv("MENTORPIECE_API_BASE", "https://api.mentorpiece.org/v1/process-ai-request")

# Инициализация Flask-приложения
app = Flask(__name__)


def call_llm(model_name, messages):
    """Вызов внешнего LLM API и возврат текстового ответа.

    Короткое объяснение для тестировщика:
    - Проверяйте поведение при отсутствии ключа API (возвращается понятная ошибка).
    - Проверяйте обработку ошибок сети и некорректного формата ответа.
    """
    # Прямой вызов API без Authorization header (по запросу пользователя).
    # ВНИМАНИЕ: если целевой API требует авторизацию, такие запросы будут отклонены.
    url = API_BASE
    headers = {
        "Content-Type": "application/json",
    }
    payload = {
        "model": model_name,
        "messages": messages,
    }

    try:
        # Отправляем POST-запрос к API и ждём JSON-ответ.
        resp = requests.post(url, headers=headers, json=payload, timeout=15)
        # Если получили 404 — возвращаем полезную подсказку вместо стектрейса.
        if resp.status_code == 404:
            return (f"Ошибка запроса к API: 404 NOT FOUND для URL: {url}. "
                    "Проверьте правильность `API_BASE` или используйте `MENTORPIECE_API_BASE` "
                    "с путём `/v1/chat/completions` или `/v1/responses` в зависимости от провайдера.")
        resp.raise_for_status()
        data = resp.json()
        # Попробуем гибко извлечь текст ответа — разные API возвращают его в разных полях.
        # 1) OpenAI-like: {'choices': [{'message': {'content': '...'}}]}
        try:
            return data['choices'][0]['message']['content']
        except Exception:
            pass
        # 2) OpenAI legacy: {'choices': [{'text': '...'}]}
        try:
            return data['choices'][0]['text']
        except Exception:
            pass
        # 3) Provider-specific: {'output': [{'content': [{'type': 'text', 'text': '...'}]}]}
        try:
            out = data.get('output') or data.get('outputs') or data.get('response')
            if out:
                # drill down to find first text
                if isinstance(out, list) and out:
                    first = out[0]
                    # nested content
                    if isinstance(first, dict):
                        # try common keys
                        for k in ('content', 'text', 'message'):
                            if k in first:
                                maybe = first[k]
                                if isinstance(maybe, str):
                                    return maybe
                                if isinstance(maybe, list) and maybe:
                                    # list of content blocks
                                    if isinstance(maybe[0], dict) and 'text' in maybe[0]:
                                        return maybe[0]['text']
                                    if isinstance(maybe[0], str):
                                        return maybe[0]
        except Exception:
            pass
        # Если ничего не подошло — вернём отладочный вывод JSON (ограничиваем длину).
        return f"Неизвестный формат ответа API: {str(data)[:1000]}"
    except requests.exceptions.RequestException as e:
        # Ошибки сети/таймаута/HTTP статуса — возвращаем понятное сообщение.
        return f"Ошибка запроса к API: {str(e)}"
    except (ValueError, KeyError, IndexError) as e:
        # Ошибки парсинга/структуры ответа.
        return f"Ошибка разбора ответа API: {str(e)}"


@app.route('/', methods=['GET'])
def index():
    # Возвращаем форму (index.html). Для теста: проверьте загрузку страницы.
    return render_template('index.html')


@app.route('/', methods=['POST'])
def translate_and_criticize():
    # Получаем данные из формы. Тестировщику: проверьте валидацию пустого ввода.
    original_text = request.form.get('text', '').strip()
    # Если язык не указан, по умолчанию — English.
    language = request.form.get('language', '').strip() or 'English'

    # Поддерживаемые языки: значение формы -> русская подпись для промпта
    supported = {
        'English': 'английский',
        'French': 'французский',
        'German': 'немецкий',
    }
    if language not in supported:
        language = 'English'
    language_for_prompt = supported[language]

    if not original_text:
        # Возвращаем страницу с сообщением об ошибке — фронтенд должен показать его.
        return render_template('index.html', error='Пожалуйста, введите текст для перевода.')

    # Шаг 1: перевод — вызываем LLM с моделью 'gpt-3.5-turbo'.
    # Для тестирования: можно подменить ответ API или проверить поведение при ошибке.
    translate_prompt = [
        {"role": "user", "content": f"Переведи следующий текст на {language_for_prompt}:\n\n{original_text}"}
    ]
    translation = call_llm('gpt-3.5-turbo', translate_prompt)

    # Шаг 2: оценка перевода — вызываем LLM с моделью 'gpt-4o'.
    # Тестировщик должен проверить, что в `critique` приходит понятный текст с оценкой и рекомендациями.
    critique_prompt = [
        {"role": "user", "content": (
            "Оцени качество перевода от 1 до 10 (где 10 — прекрасно), кратко объясни выбор оценки и "
            "предложи конкретные рекомендации по улучшению перевода. \n\n"
            f"Оригинал:\n{original_text}\n\nПеревод:\n{translation}\n\n"
            "Верни ответ в удобочитаемом виде: оценка, комментарий и рекомендации."
        )}
    ]

    critique = call_llm('gpt-4o', critique_prompt)

    # Возвращаем шаблон с переданными данными — тестируйте, что все поля отображаются корректно.
    return render_template('index.html', original=original_text, translation=translation, critique=critique, language=language)


if __name__ == '__main__':
    # Запуск в режиме разработки. Для продакшна используйте WSGI-сервер.
    app.run(host='0.0.0.0', port=5000, debug=True)
