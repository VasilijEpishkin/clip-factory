# Ревизия GitHub stars для студии и каналов — 23.11.2026

Всего звёзд 342. 37 уже есть в документах проекта, 305 новых. Отбор под задачу: аналитика ниши → ролики (длинные и Shorts) → загрузка на YouTube, затем TikTok и Instagram. Отбирали для Claude (роль CEO и продюсера) и Hermes-профилей `clip` (монтаж и проверка) и `smm` (публикации).

Правило установки: ничего не ставить без «ок» владельца. Каждый новый skill сначала прогонять через SkillSpector.

## Решения владельца (23.11.2026)

| Репозиторий | Решение | Состояние |
|---|---|---|
| [NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector) | Уже работает в Hermes: `hermes-agent/tools/skillevaluator_scan.py` проверяет каждую установку, шаг «Static check» в `~/.hermes/shared-skills/agent-ops/skill-authoring` + политика `assets/skillevaluator-hermes.yaml`. Установлены `skillevaluator` 1.0.1 и `skillspector` 2.12.0 (SkillEvaluator ждёт 2.13.4, работает и так). | Перенесено в Claude Code: шаг 5 в `~/.claude/skills/authoring-skills`, политика `assets/skillevaluator-claude.yaml`, новый навык `~/.claude/skills/vetting-skills` (проверка чужого навыка до установки). Оба навыка проходят линтер и Tier 1 без high |
| [Anil-matcha/AI-Youtube-Shorts-Generator](https://github.com/Anil-matcha/AI-Youtube-Shorts-Generator) | В стек | Внесён в `catalog/tools.json` (разделы 3 и 6), статус `optional-pilot`. Только `--mode local` + ключ Gemini: режим по умолчанию идёт через платный MuAPI. Не установлен; сначала сравнить с `clip.py` на одном ролике |
| [ilyautov/humanizer-ru](https://github.com/ilyautov/humanizer-ru) | Только если качественный | Уже стоит в Hermes-профиле `job` (v3.32.0). Качество высокое: правила на ~3,5 тыс. строк, запрет добавлять факты, сверка с исходником, проверка свежим читателем, сканер-метрика. Tier 1: critical нет; 6 high — это локальный `__pycache__` и частично разобранный большой `catalog.md`; скрипты без сети и без запуска команд. Для Claude нужна адаптация имён инструментов и зависимости `razdel`, `pymorphy3`. Ставить, если ролики будут на русском |
| [shanselman/gputaskman](https://github.com/shanselman/gputaskman) | Не нужен | Тяжёлые задачи идут в Colab |
| [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch), [teng-lin/notebooklm-py](https://github.com/teng-lin/notebooklm-py), [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | Не обсуждались | Кандидаты; ставить через `vetting-skills` |

Для SEO-роли используется уже установленный `claude-seo` (агенты `seo-*`).

## Бесплатная инфраструктура (звёзды от 23.11)

[DigitalPlatDev/FreeDomain](https://github.com/DigitalPlatDev/FreeDomain), [ripienaar/free-for-dev](https://github.com/ripienaar/free-for-dev), [awesome-selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted) — это каталоги, ставить нечего. Что из них пригодится каналу:

| Задача | Бесплатный вариант | Оговорка |
|---|---|---|
| Свой адрес для канала (сайт, ссылки, почта) | DigitalPlat FreeDomain: поддомены `.dpdns.org`, `.us.kg`, `.qzz.io`, свои NS | Бесплатные зоны часто в спам-списках: для ссылки в шапке хватит, для бренда лучше купить домен (~$10 в год) |
| DNS | Cloudflare (бесплатный тариф), deSEC | — |
| Почта для сотрудничества на своём домене | ImprovMX или forwardemail.net (пересылка в Gmail) | Нужен домен |
| Страница «все ссылки» / пресс-кит | Cloudflare Pages, Netlify, GitHub Pages; LittleLink (шаблон, MIT) | — |
| Короткие ссылки со статистикой | Kutt, Shlink (self-hosted) | Нужен сервер; на старте хватит UTM в YouTube Studio |
| Аналитика сайта | Umami (MIT) | Только если будет сайт |
| Расписание постов в YouTube / TikTok / Instagram | Postiz (self-hosted, AGPL) | Нужны сервер и подключённые аккаунты; пока TikTok и Instagram нет — не ставим |
| Автоматизация | Activepieces (MIT), n8n | То же |
| Запасная генерация картинок | Pollinations.AI (без ключа) | Качество ниже Codex и Nano Banana; права на картинки проверить |
| Запасные LLM-токены | Gonka Broker (1M токенов в месяц) | Нужна регистрация |

Хранилище для рендеров не нужно: на Диске 5 ТБ (Google AI Pro).

## Берём позже, по потребности

| Репозиторий | Когда пригодится | Ограничение |
|---|---|---|
| [fspecii/HeartMuLa-Studio](https://github.com/fspecii/HeartMuLa-Studio) | Своя музыка на T4: нужно от 10 ГБ видеопамяти, у T4 16 ГБ | Нет лицензии на код. Лицензию модели проверить до коммерческого использования |
| [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) + [enescingoz/awesome-n8n-templates](https://github.com/enescingoz/awesome-n8n-templates) | Расписание публикаций в TikTok и Instagram, когда появятся аккаунты | Нужен свой n8n |
| [bradautomates/head-of-content](https://github.com/bradautomates/head-of-content) | Брать методику (поиск «выбросов» по просмотрам, разбор хуков) — у нас уже есть `last30days` и `yt-*` | Нужны платные Apify и TubeLab, macOS |
| [every-app/open-seo](https://github.com/every-app/open-seo) | Ключевые слова для блога или сайта канала | Платный DataForSEO |
| [elebumm/RedditVideoMakerBot](https://github.com/elebumm/RedditVideoMakerBot) | Только если выберем формат «истории с Reddit» | GPL-3.0. Риск «повторно используемого контента» для монетизации YouTube |
| [duixcom/Duix-Avatar](https://github.com/duixcom/Duix-Avatar) | Если нужен говорящий ведущий-аватар | Только Windows, лицензия не стандартная |
| [microsoft/TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | 3D-модель героя из картинки для Blender | Тестировалось на H100, на T4 вряд ли |
| [cheaper-inference/OmniRoute](https://github.com/cheaper-inference/OmniRoute) | Один адрес для бесплатных тарифов разных LLM | Свои ключи у каждого провайдера, следить за правилами провайдеров |
| [nesquena/hermes-webui](https://github.com/nesquena/hermes-webui), [outsourc-e/hermes-workspace](https://github.com/outsourc-e/hermes-workspace) | Управлять Hermes с телефона | Открывать только в локальной сети или через туннель с паролем |

## Не берём для этой задачи
Трейдинг, химия и биология, поиск работы, OSINT, твики Windows, списки «awesome», фреймворки RAG и памяти, оркестраторы агентов. Они не связаны с роликами и каналами. Коллекции skills (agency-agents, gstack) уже стоят.

## Что уже есть в студии и закрывает роли
- **Аналитика и ниша**: `last30days`, `yt-viral`, `yt-plan`, `yt-audit`, `yt-retention`, YouTube Data/Analytics API (MCP `youtube`, токен рабочий), `video-analyzer`, `docs/niche-analysis.md`.
- **Сценарий**: `yt-script`, `no-ai-slop`, `video-shotcraft`.
- **Производство**: Codex image generation, приложение Gemini (Nano Banana Pro, Veo, Lyria), Google Flow (вручную владелец), Gemini TTS, Remotion, Hyperframes, ffmpeg, Blender.
- **Упаковка**: `yt-package`, `yt-seo`, `yt-chapters`, `higgsfield-youtube-thumbnail`.
- **Публикация**: YouTube API, только Private до «ок» владельца. Для TikTok и Instagram нет аккаунтов и API-доступа.

## Распределение ролей
| Роль | Кто | Инструменты |
|---|---|---|
| CEO и продюсер: ниша, план, приёмка | Claude | `yt-plan`, `hyperresearch`, `last30days`, YouTube API |
| Аналитик | Claude, Hermes `res` | `yt-viral`, `yt-audit`, `video-analyzer`, `notebooklm-py` |
| Сценарист | Claude | `yt-script`, `no-ai-slop`; `humanizer-ru` для русских текстов |
| Производство | Claude + владелец во Flow | Codex, Gemini, Flow, TTS, Remotion/Hyperframes + `gsap-skills` |
| Монтаж и проверка, Shorts из длинных | Hermes `clip` | `clip.py`, ffmpeg, AI-Youtube-Shorts-Generator (`--mode local`), Whisper |
| SEO и упаковка | Claude | `claude-seo` (`seo-*`), `yt-seo`, `yt-package` |
| Публикация | Claude (YouTube), Hermes `smm` (другие сети позже) | YouTube API |
