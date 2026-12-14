# Secure FastAPI CI

[![Secure build](https://github.com/NikitosikRampage/secure-fastapi-ci/actions/workflows/secure-build.yml/badge.svg)](https://github.com/NikitosikRampage/secure-fastapi-ci/actions/workflows/secure-build.yml)

Минимальный FastAPI-сервис, на котором показано, как проверки безопасности могут остановить публикацию Docker-образа.

| Проверка | Что происходит при срабатывании |
| --- | --- |
| Тесты API и политики публикации | Конвейер останавливается при падении теста. |
| pip-audit | Срабатывание для зависимости из списка блокирует дальнейшую сборку. |
| Gitleaks | Находит секреты в рабочем дереве. Значения скрываются в выводе. |
| Trivy и `ci/gate.py` | Критическая находка или отсутствующий либо недействительный отчёт блокируют публикацию. |

В pull request выполняются проверки без доступа на запись в реестр. После push в `main` отдельная задача публикует в GHCR **тот же проверенный образ**, помечая его SHA коммита. Образ запускается от пользователя с UID 10001. JSON-отчёт Trivy доступен в артефактах прогона, если сканер его сформировал.

## Локальный запуск

```sh
docker build -t secure-fastapi-ci .
docker run --rm -p 127.0.0.1:8000:8000 secure-fastapi-ci
curl http://127.0.0.1:8000/health
```

Ответ API: `{"status":"ok"}`.

## Проверка блокировки

В GitHub Actions запустите Secure build вручную с параметром `simulate_critical`. После проверки настоящего образа отдельный шаг подаёт синтетический отчёт в тот же скрипт. Контрольный прогон должен завершиться ошибкой на этом шаге. Ручной прогон не публикует образ.

```sh
python -m pip install --require-hashes -r requirements.txt
python -m pip install httpx
python -m unittest discover -s tests -v
```

Тесты передают в тот же скрипт, который вызывает CI, синтетические отчёты Trivy. Отчёт без критических находок возвращает код 0. Запись `DEMO-CRITICAL` даёт код 1. Пустой отчёт даёт код 2. Синтетическая запись нужна для проверки правила публикации и не описывает реальный пакет или CVE.

[Документация Trivy по JSON-отчётам](https://github.com/aquasecurity/trivy/blob/main/docs/guide/configuration/reporting.md) · [Публикация образов в GitHub Actions](https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images)
