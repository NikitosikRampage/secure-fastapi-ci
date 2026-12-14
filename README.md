# Secure FastAPI CI

[![Сборка main](https://github.com/NikitosikRampage/secure-fastapi-ci/actions/workflows/secure-build.yml/badge.svg?branch=main&event=push)](https://github.com/NikitosikRampage/secure-fastapi-ci/actions/workflows/secure-build.yml?query=branch%3Amain+event%3Apush)

FastAPI-сервис с маршрутом `GET /health`. GitHub Actions запускает тесты, проверяет Python-зависимости и исходники, затем собирает и сканирует Docker-образ. После успешных проверок конвейер публикует образ в GitHub Container Registry (GHCR).

## Как проходит сборка

| Этап | Что проверяется |
| --- | --- |
| Тесты | `/health` возвращает HTTP 200 и `{"status":"ok"}`. Несуществующий маршрут возвращает 404. Отдельные тесты проверяют правило публикации. |
| pip-audit | Проверяет зафиксированные в `requirements.txt` версии Python-зависимостей. При находке проверка завершается ошибкой. |
| Gitleaks | Ищет секреты в рабочем дереве. Значения найденных секретов маскируются в выводе. |
| Docker | Собирает образ и проверяет, что процесс запускается с UID 10001. Зависимости устанавливаются с проверкой SHA-256 из `requirements.txt`. |
| Trivy | Сканирует собранный образ и формирует `trivy.json`. Скрипт `ci/gate.py` останавливает конвейер при критической находке, отсутствующем или некорректном отчёте. |

В pull request запускается задача `verify` без доступа на запись в реестр. При push в `main` она сохраняет проверенный образ как артефакт. Задача `publish` загружает этот же образ и публикует его с тегом SHA коммита. Образ не пересобирается между сканированием и публикацией. Право `packages: write` выдано только задаче `publish`.

Отчёт Trivy доступен в разделе **Artifacts** на странице прогона под именем `trivy-report`, если сканер успел его сформировать. Уровни ниже `CRITICAL` остаются в отчёте и сами по себе не блокируют публикацию образа.

[Подробный разбор конвейера и отчётов](docs/pipeline.md)

## Результаты прогонов

| Прогон | Что произошло |
| --- | --- |
| [Сборка из main](https://github.com/NikitosikRampage/secure-fastapi-ci/actions/runs/49335243046) | Проверки прошли, образ опубликован в GHCR. |
| [Контрольная блокировка](https://github.com/NikitosikRampage/secure-fastapi-ci/actions/runs/49335244046) | Скрипт получил синтетическую находку `DEMO-CRITICAL` и вернул код 1. GitHub Actions отметил прогон как неуспешный. |

Бейдж в начале README показывает только сборки от push в `main`. Ручная проверка блокировки отображается отдельно в истории Actions.

## Запуск локально

Соберите и запустите контейнер из корня репозитория.

```sh
docker build -t secure-fastapi-ci .
docker run --rm -p 127.0.0.1:8000:8000 secure-fastapi-ci
```

Во втором терминале проверьте ответ API. Ожидается `{"status":"ok"}`.

```sh
curl -fsS http://127.0.0.1:8000/health
```

Для тестов без Docker используйте Python 3.13 в отдельном виртуальном окружении.

```sh
python -m pip install --require-hashes -r requirements.txt
python -m pip install httpx
python -m unittest discover -s tests -v
```

## Как повторить проверку блокировки

В GitHub откройте **Actions → Secure build → Run workflow** и включите `simulate_critical`. После проверки настоящего образа сценарий подаст в `ci/gate.py` синтетический отчёт. Для этого опыта не требуется добавлять уязвимую зависимость. Ручной прогон не публикует образ.

Коды завершения `ci/gate.py`: `0` — критических находок нет, `1` — обнаружена критическая находка, `2` — отчёт не удалось прочитать или он не соответствует ожидаемой структуре.

## Где смотреть код

- [Сервис и маршрут /health](app.py)
- [Dockerfile](Dockerfile)
- [Конвейер GitHub Actions](.github/workflows/secure-build.yml)
- [Правило блокировки](ci/gate.py) и [пять автоматических тестов](tests/test_service.py)

[Формат JSON-отчётов Trivy](https://github.com/aquasecurity/trivy/blob/main/docs/guide/configuration/reporting.md) · [Публикация Docker-образов в GitHub Actions](https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images)
