# PipeCounter

Веб-приложение для автоматического подсчёта труб
на промышленных предприятиях с использованием
компьютерного зрения.

## Возможности

- Адаптивный интерфейс для мобильных устройств.
- Загрузка фотографий из галереи и с камеры.
- Автоматическое распознавание и подсчёт труб.
- Визуальная маркировка обнаруженных объектов.
- Поддержка JPEG, PNG, HEIC, HEIF и WebP.
- Автоматическое архивирование фотографий.
- Сохранение статистики и координат объектов.
- REST API для обработки изображений.
- Автоматическое исключение повторных обнаружений.
- Визуализация отброшенных дубликатов.
- Динамическая настройка параметров распознавания.
- Удалённый доступ через Cloudflare Tunnel.
- Единый сценарий запуска приложения.

## Стек технологий

- Python
- Flask
- Ultralytics YOLO
- PyTorch
- OpenCV
- Pillow
- HTML, CSS, JavaScript

## Установка

Установить необходимые зависимости:

    pip install -r requirements.txt

Поместить файл весов нейросети final_weights.pt
в корневую папку проекта.

## Запуск

    python app.py

После запуска приложение доступно по адресу:
http://localhost:5000

## Планы развития

- [x] Базовый алгоритм распознавания труб.
- [x] Мобильный веб-интерфейс.
- [x] Поддержка фотографий HEIC и HEIF.
- [x] Автоматическое архивирование результатов.
- [ ] Развёртывание на удалённом сервере.
- [ ] Авторизация пользователей.
- [ ] История выполненных подсчётов.
- [ ] Выбор области распознавания.
- [ ] Автоматическая группировка труб по палетам.
- [ ] Ручная корректировка результатов.
- [ ] Экспорт статистики в Excel.
- [ ] Оптимизация производительности через ONNX.
- [ ] Автономное мобильное приложение.

## Используемая модель

В основе распознавания лежит модель из проекта
PipesCounting:

https://github.com/IvanFenster/PipesCounting

Веса сторонней модели не распространяются
в составе данного репозитория.

## Статус проекта

Проект находится на стадии активной разработки
и экспериментального тестирования.

Текущая версия: v0.3.0.

## Acknowledgements and Third-Party Resources

PipeCounter is an independently developed web application for automated counting of industrial steel pipes and profiles.

The current prototype uses pretrained detection weights from the following project:

**PipesCounting — Team 42**

- Ivan Fenster
- Alexander Povarov
- Konstantin Spirin
- Ignat Sukhanovskii
- Andrey Bushin

Original repository:
https://github.com/IvanFenster/PipesCounting

**Training dataset referenced by the original project:**

PipesCounting_Dataset by Ignat, published on Roboflow Universe.

- Dataset: https://universe.roboflow.com/ignat/pipescounting_dataset-t7yey
- Dataset license: CC BY 4.0
- License URL: https://creativecommons.org/licenses/by/4.0/

PipeCounter introduces its own web interface, backend API, image processing pipeline, duplicate filtering, dynamic inference configuration and result storage.

Third-party model weights are not distributed with this repository. Their licensing and commercial usage rights remain subject to the respective rights holders' terms.

This project is independent and is not affiliated with or endorsed by the original authors.
