# Настройка домашнего ПК с Fedora

На целевой Fedora нужен обычный пользователь с правами sudo. Для удалённой настройки укажите адрес ПК в `inventory.ini` и проверьте доступ по SSH.

| Режим | Проверить подключение и пользователя | Применить настройки |
| --- | --- | --- |
| На текущем ПК | `./setup.sh local --tags ping` | `./setup.sh local -K` |
| По SSH | `./setup.sh ssh -u USER --tags ping` | `./setup.sh ssh -u USER -K` |

Замените USER на имя пользователя целевого ПК. Флаг `-K` запрашивает пароль sudo. При беспарольном sudo можно опустить `-K`.

Оба режима используют `main.yaml`. Полный запуск обновляет пакеты Fedora и настраивает драйверы. Скрипт требует явного выбора режима. При прямом запуске `ansible-playbook main.yaml` из каталога проекта по умолчанию используется SSH через `inventory.ini`.

## Подготовка

Перед локальным запуском и подключением по SSH `setup.sh` вызывает `scripts/install-ansible.sh`. На Fedora с DNF5 он проверяет установленный RPM и при необходимости выполняет `sudo dnf5 install -y ansible` на машине запуска. Если установлен только `ansible-core`, скрипт добавит полный пакет. Подготовку можно запустить отдельно командой `./scripts/install-ansible.sh`.

На машине без DNF5 нужен готовый `ansible-playbook`. Если в вашей сборке отсутствуют коллекции проекта, установите их командой

```bash
ansible-galaxy collection install -r requirements.yaml
```

## Структура

`main.yaml` проверяет подключение, Fedora и пользователя, затем запускает роли по порядку. В каждой роли `tasks/main.yaml` задаёт порядок задач. Шаблоны лежат в `templates/` своей роли, шрифты — в `roles/system/files/`.

| Роль | Что делает | Теги отдельных шагов |
| --- | --- | --- |
| `system` | Настраивает Fedora, драйверы, папки, секреты, SSH, консольные инструменты, Kitty, шрифты, Flatpak и Flathub | `drivers`, `timezone`, `codecs`, `hostname`, `folders`, `secrets`, `network`, `packages`, `flatpak`, `ai`, `fonts`, `theme`, `git` |
| `apps` | Устанавливает приложения из Flathub, VSCodium и Syncthing | `apps`, `codium`, `syncthing` |
| `gnome` | Настраивает оформление, обои, раскладки и расширения | `gnome`, `theme`, `keyboard`, `wallpaper`, `extensions`, `blur-my-shell`, `dash-to-dock`, `rounded-window-corners` |
| `flutter_dev_setup` | Настраивает Flutter для Linux, Android и Web на x86_64 | `flutter`, `flutter-packages` |

При первом запуске используйте полный сценарий, чтобы установить зависимости. Для повторного запуска можно выбрать роль или отдельные шаги. В `roles/system/tasks/packages/` у каждой программы есть файл с установкой и настройками. Имя файла без расширения служит тегом. Например, `--tags yazi` подключает COPR, устанавливает Yazi, создаёт конфиги и добавляет команду `y`.

- `./setup.sh local --tags syncthing -K` устанавливает Syncthing из Fedora, запускает пользовательскую службу и включает её автозапуск при входе. Добавьте устройства и выберите общие папки в [локальном веб-интерфейсе](http://127.0.0.1:8384/).
- `./setup.sh local --tags rounded-window-corners` ставит Rounded Window Corners Reborn для GNOME 51. Радиус скругления составляет 15 пикселей, включая развёрнутые и полноэкранные окна. После установки заново войдите в сеанс GNOME.
- `timezone` задаёт часовой пояс `system_timezone` (по умолчанию `Europe/Minsk`).
- `wallpaper` устанавливает `roles/gnome/files/foo.png` как фон рабочего стола для обеих тем GNOME. Изображение заполняет экран с сохранением пропорций.
- `keyboard` добавляет русскую раскладку GNOME, сохраняя текущие источники ввода. Если список пуст, задаёт US и RU. Переключение по умолчанию — Super + Пробел.
- `./setup.sh local --tags dash-to-dock -K` устанавливает и включает Dash to Dock. Если док не появился, выйдите из сеанса GNOME и войдите снова.
- `./setup.sh local --tags blur-my-shell -K` устанавливает RPM Blur my Shell и включает расширение. Настройки расширений лежат в `roles/gnome/files/extensions.ini`. Чтобы найти нужный ключ, запустите `dconf watch /org/gnome/shell/extensions/` и измените параметр в интерфейсе GNOME. Если эффект не появился, выйдите из сеанса GNOME и войдите снова.
- `codecs` подключает RPM Fusion Free и устанавливает дополнительные кодеки FFmpeg и GStreamer. В режиме `--check` проверяется только пакет ключей.
- `update` обновляет RPM-пакеты Fedora.
- `drivers` последовательно запускает `update.yaml`, `drivers.yaml` и `nvidia.yaml`. Тег `nvidia` выполняет подготовку прошивок, Mesa и ядра и проверяет RTX 4060 без общего обновления Fedora.
- `packages` запускает установку и настройку всех системных программ, включая Codex и OpenCode.
- `bash` подключает bash-completion и добавляет `~/.local/bin` в PATH. Этот шаг также выполняется для тегов `git`, `python` и `node`. После настройки откройте новый терминал.
- `git` добавляет сокращения для статуса (`git st`), веток (`git br`, `git sw имя`, `git new имя`), коммита (`git cm "описание"`), изменений (`git df`, `git ds`), снятия файла с индекса (`git unstage файл`) и истории (`git lg`, `git last`).
- `python` устанавливает Python 3, pip и uv с автодополнением. В каталоге проекта создайте окружение через `uv venv` или синхронизируйте зависимости существующего проекта через `uv sync`.
- `node` устанавливает Node.js и npm из Fedora, добавляет автодополнение npm и задаёт в `~/.npmrc` префикс `~/.local` для `npm install -g` без sudo.
- `ai` запускает Codex и OpenCode. Установщикам нужен curl. Авторизацию OpenCode выполните отдельно.
- `./setup.sh local --tags opencode` устанавливает только OpenCode CLI, создаёт ссылку `~/.local/bin/opencode` и проверяет запуск через `opencode --version`.
- `secrets` импортирует пару ключей home-pc и список разрешённых ключей без установки программ.
- `theme` обновляет конфиги терминала, консольных программ и оформление GNOME без установки пакетов.

```bash
./setup.sh local --list-tags
./setup.sh local --tags drivers -K
./setup.sh ssh -u USER --tags git,yazi -K
./setup.sh local --tags theme
./setup.sh local --skip-tags gnome
```

## Настройки

Оба режима используют файлы в `group_vars/home_pc/`. В `settings.yaml` проверьте имя ПК, автора Git, адреса SSH и путь к флешке. В `folders.yaml` перечислены домашние каталоги, в `theme.yaml` хранится палитра. Для личных изменений можно передать `-e @local.yaml`. Git игнорирует этот файл.

В `roles/system/defaults/main.yaml` задан список вспомогательных утилит `system_packages`. Их устанавливает `packages/utilities.yaml`. Состав настраиваемых программ задают импорты в `roles/system/tasks/main.yaml`. Для исключения отдельной программы используйте, например, `--skip-tags kitty`. В `flatpak_apps` в `roles/apps/defaults/main.yaml` добавьте идентификаторы графических приложений из Flathub. По умолчанию в список включены Obsidian (`md.obsidian.Obsidian`), Google Chrome (`com.google.Chrome`) и Telegram Desktop (`org.telegram.desktop`). Оба списка можно переопределить в `local.yaml`. После настройки системы применить его отдельно можно командой `./setup.sh local --tags apps -K`.

## SSH и флешка

Для первого запуска подключите флешку к домашнему ПК, откройте её в файловом менеджере и выполните от обычного пользователя Fedora:

```bash
./setup.sh local --tags ssh -K
```

Полный запуск также выполняет эти задачи. Перед применением убедитесь, что на ноутбуке доступен закрытый ключ home-laptop. **После настройки sshd вход по паролю отключается для всех, а по ключу разрешён только пользователю настройки.** Другие ключи в его `~/.ssh/authorized_keys` удаляются. Сетевой экран не изменяется.

- Для исходящих подключений берётся пара `ssh_keys/home-pc/home-pc-ssh-key` и `.pub` на флешке `secrets_vault`. Файлы копируются в `~/.ssh/` без перезаписи существующих файлов.
- Для входа используется `ssh_keys/authorized_keys/home-pc/authorized_keys`. Для доступа только с home-laptop оставьте в файле только его публичный ключ. Ansible доверяет всему списку на флешке. Тег `authorized_keys` обновляет только этот файл на ПК. Тег `sshd` также устанавливает и включает службу. Если список отсутствует или пуст, эти задачи пропускаются, действующие настройки службы сохраняются.
- В режимах `local` и `ssh` подключите флешку к машине, с которой запускаете Ansible. По умолчанию Ansible ищет её в `/run/media/$USER/secrets_vault` пользователя запуска. Для другого пути передайте `-e vault_root=/путь/к/флешке`. Подключайтесь с ноутбука под той же учётной записью, например `./setup.sh ssh -u USER --private-key ~/.ssh/home-laptop-ssh-key --tags ping`.

## Flutter для Linux, Android и Web

На Fedora x86_64 запустите роль отдельно. Передавайте параметр принятия лицензий только если согласны с условиями Android SDK.

```bash
./setup.sh local --tags flutter -K -e flutter_accept_android_licenses=true
source ~/.bashrc
flutter doctor -v
flutter devices
```

По умолчанию роль оставляет принятие лицензий пользователю. При первой установке без этого параметра выполните после запуска `source ~/.bashrc`, затем `sdkmanager platform-tools` и повторите `./setup.sh local --tags flutter -K`.

- В `~/Tools/fvm` находится FVM. Он хранит версии Flutter вместе с Dart в `~/SDK/flutter/versions`. Путь к SDK для редактора — `~/SDK/flutter/default`. По умолчанию используется канал stable. Для конкретного выпуска передайте `-e flutter_version=X.Y.Z`.
- В `~/SDK/android` находятся Android SDK, Platform Tools, Build Tools и NDK. Для сборки используется Temurin JDK 21 из `~/SDK/jdk-21`. Для запуска подключите телефон с включённой отладкой по USB и подтвердите доступ. Эмулятор и Android Studio роль не устанавливает.
- Тег `flutter-packages` устанавливает системные зависимости сборки Linux и Chromium для Web. Для проверки запустите в каталоге Flutter-проекта `flutter run -d linux`, `flutter run -d chrome` или `flutter build apk --debug`.

Роль добавляет в `~/.bashrc` блок ANSIBLE FLUTTER. После обновления окружения перезапустите открытые терминалы редактора.
