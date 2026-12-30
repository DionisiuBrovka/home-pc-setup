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

`main.yaml` проверяет подключение, Fedora и пользователя, затем запускает роли по порядку. В каждой роли `tasks/main.yaml` перечисляет импорты в порядке запуска и их теги. Установка, включение и настройки программы собраны в одном файле задач. Шаблоны лежат в `templates/` своей роли, шрифты — в `roles/system/files/`.

| Роль | Что делает | Теги отдельных шагов |
| --- | --- | --- |
| `system` | Настраивает Fedora, драйверы, папки, секреты, SSH, консольные инструменты, Kitty, шрифты, Flatpak и Flathub | `drivers`, `timezone`, `codecs`, `hostname`, `folders`, `secrets`, `network`, `packages`, `utilities`, `bat`, `tldr`, `scrcpy`, `yt-dlp`, `flatpak`, `ai`, `fonts`, `theme`, `git` |
| `apps` | Устанавливает приложения из Flathub, Handy, VSCodium и Syncthing | `apps`, `flatpak-apps`, `chrome`, `obsidian`, `telegram`, `drift`, `orcaslicer`, `krita`, `mission-center`, `podman-desktop`, `blender`, `godot`, `freecad`, `audacity`, `handy`, `handy-paste`, `codium`, `syncthing` |
| `gnome` | Настраивает оформление, обои, раскладки и расширения | `gnome`, `favorites`, `app-grid`, `theme`, `papirus`, `keyboard`, `shortcuts`, `wallpaper`, `extensions`, `vitals`, `caffeine`, `blur-my-shell`, `dash-to-dock`, `rounded-window-corners` |
| `flutter_dev_setup` | Настраивает Flutter для Linux, Android и Web на x86_64 | `flutter`, `flutter-packages`, `fvm`, `java`, `android`, `android-studio`, `flutter-sdk` |

При первом запуске используйте полный сценарий, чтобы установить зависимости. Для повторного запуска можно выбрать роль или отдельные шаги. В `roles/system/tasks/packages/` у каждой программы есть файл с установкой и настройками. Имя файла без расширения служит тегом. Например, `--tags yazi` подключает COPR, устанавливает Yazi, создаёт конфиги и добавляет команду `y`.

- `bat` устанавливает bat из Fedora. В новом интерактивном Bash `b` запускает bat, `bn` выводит строки с номерами, `cat` показывает содержимое с подсветкой без рамки и постраничного просмотра. Для обычного cat используйте `command cat`.
- `tldr` устанавливает клиент в отдельное пользовательское окружение uv. Попробуйте `tldr tar`. Для загрузки справки нужен интернет.
- `scrcpy` устанавливает сборку Linux x86_64 с ADB в `~/Tools/scrcpy`. Включите отладку по USB на телефоне, подключите его, запустите `scrcpy` и подтвердите подключение на устройстве.
- `./setup.sh local --tags mission-center,podman-desktop,blender,freecad,audacity -K` устанавливает пять приложений из системного Flathub. На чистой системе добавьте тег `flatpak`. Для Podman Desktop роль устанавливает Podman из Fedora и включает пользовательский `podman.socket`.
- `./setup.sh local --tags godot -K` устанавливает стандартную сборку Godot Engine с GDScript из Flathub. Запуск из терминала — `flatpak run org.godotengine.Godot`.
- Ctrl+Shift+Esc открывает Mission Center. Сочетание задаёт `mission_center_shortcut` в роли `apps`.
- `./setup.sh local --tags favorites` восстанавливает список и порядок закреплённых приложений в доке GNOME из `gnome_favorite_apps` в `group_vars/home_pc/settings.yaml`. Полный запуск также заменяет текущие закрепления этим списком.
- `./setup.sh local --tags app-grid` распределяет приложения по семи папкам GNOME. Состав этих папок задаёт `group_vars/home_pc/app_folders.yaml`. Повторный запуск восстановит указанные списки. Остальные папки и закрепления в доке сохраняются. GNOME может скрывать закреплённые приложения в сетке.
- `./setup.sh local --tags vitals` устанавливает и включает Vitals для GNOME 51 со стандартными настройками. После установки заново войдите в сеанс GNOME.
- `caffeine` устанавливает и включает расширение Caffeine для GNOME 51. После повторного входа в сеанс используйте переключатель в быстрых настройках для временного отключения автоматического перехода в сон.
- `./setup.sh local --tags yt-dlp -K` устанавливает [yt-dlp](https://github.com/yt-dlp/yt-dlp) для Linux x86_64 в `~/Tools/yt-dlp`, включает Node.js и создаёт ссылку `~/.local/bin/yt-dlp`. Если нужны зависимости, роль устанавливает FFmpeg и Node.js из Fedora.
- `./setup.sh local --tags syncthing -K` устанавливает Syncthing из Fedora, запускает пользовательскую службу и включает её автозапуск при входе. Добавьте устройства и выберите общие папки в [локальном веб-интерфейсе](http://127.0.0.1:8384/).
- `./setup.sh local --tags rounded-window-corners` ставит Rounded Window Corners Reborn для GNOME 51. Радиус скругления составляет 15 пикселей, включая развёрнутые и полноэкранные окна. После установки заново войдите в сеанс GNOME.
- `./setup.sh local --tags papirus -K` устанавливает Papirus-Dark с зелёными папками в `~/.local/share/icons` и включает тему значков GNOME.
  В `group_vars/home_pc/folders.yaml` список `papirus_folder_icons` задаёт значки для папок из `user_folders`. Уже назначенные значки сохраняются. Чтобы создать папки и применить значки за один запуск, используйте `--tags folders,papirus`.
- `timezone` задаёт часовой пояс `system_timezone` (по умолчанию `Europe/Minsk`).
- `wallpaper` устанавливает `roles/gnome/files/foo.png` как фон рабочего стола для обеих тем GNOME. Изображение заполняет экран с сохранением пропорций.
- `keyboard` добавляет русскую раскладку GNOME, сохраняя текущие источники ввода. Если список пуст, задаёт US и RU. Переключение по умолчанию — Super + Пробел.
- `./setup.sh local --tags shortcuts -K` добавляет Ctrl+Super+S для вызова панели снимков экрана GNOME, сохраняя Print и другие назначенные сочетания. Сочетание задаёт `gnome_screenshot_shortcut`.
- `./setup.sh local --tags dash-to-dock -K` устанавливает и включает Dash to Dock. Если док не появился, выйдите из сеанса GNOME и войдите снова.
- `./setup.sh local --tags blur-my-shell -K` устанавливает RPM Blur my Shell и включает расширение. Настройки Blur my Shell лежат в `roles/gnome/files/blur-my-shell.ini`. Чтобы найти нужный ключ, запустите `dconf watch /org/gnome/shell/extensions/` и измените параметр в интерфейсе GNOME. Если эффект не появился, выйдите из сеанса GNOME и войдите снова.
- `codecs` подключает RPM Fusion Free и устанавливает дополнительные кодеки FFmpeg и GStreamer. В режиме `--check` проверяется только пакет ключей.
- `update` обновляет RPM-пакеты Fedora.
- `drivers` сначала обновляет систему через `update.yaml`, затем выполняет все шаги установки драйверов из `drivers.yaml`. Тег `nvidia` выполняет подготовку прошивок, Mesa и ядра и проверяет RTX 4060 без общего обновления Fedora.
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

## Как изменить набор программ

| Что нужно изменить | Где искать |
| --- | --- |
| Python, pip и uv | `roles/system/tasks/packages/python.yaml` |
| Node.js и npm | `roles/system/tasks/packages/node.yaml` |
| curl, which, unzip и tar | Отдельные файлы в `roles/system/tasks/packages/`, общий тег `utilities` |
| Приложения и службы | `roles/apps/tasks/` |
| Расширения GNOME | `roles/gnome/tasks/extensions/` |
| FVM, Java, Android SDK и Flutter | `roles/flutter_dev_setup/tasks/` |

Для разового исключения программы используйте `--skip-tags kitty`. Для постоянного изменения набора программ отредактируйте импорты в `tasks/main.yaml` нужной роли. Старые переменные `system_packages` и `flatpak_apps` больше не применяются. Если вы задавали их в `local.yaml`, перенесите изменения в список импортов перед полным запуском.

Чтобы добавить приложение из Flathub, скопируйте `roles/apps/tasks/orcaslicer.yaml`, замените название и идентификатор приложения. В `roles/apps/tasks/main.yaml` добавьте импорт с собственным тегом и общим тегом `flatpak-apps`. Например, для OrcaSlicer запись выглядит так

```yaml
- ansible.builtin.import_tasks: orcaslicer.yaml
  tags: [orcaslicer, flatpak-apps]
```

На чистой системе включите тег `flatpak` для подключения Flathub. На настроенной машине достаточно тега приложения.

```bash
./setup.sh local --tags flatpak,orcaslicer -K
./setup.sh local --tags orcaslicer -K
./setup.sh local --tags flatpak-apps --skip-tags telegram -K
```

## Handy в GNOME Wayland

`./setup.sh local --tags handy -K` устанавливает AppImage для x86_64 с проверкой SHA-256, ярлык GNOME и [настройки диктовки](https://handy.computer/docs/linux). Откройте Handy из меню и выберите модель с поддержкой нужного языка. Нажмите Ctrl+Alt+Пробел для начала записи и ещё раз для остановки. Сочетание задаёт `handy_shortcut`.

Для автовставки используются wl-clipboard и системная служба ydotool. Ярлык и сочетание передают Handy путь к сокету `/run/ydotool/handy`. Программы текущего пользователя могут имитировать ввод через этот сокет. Роль не добавляет пользователя в группу input. Чтобы пропустить настройку службы при установке, добавьте `--skip-tags handy-paste`.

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
- В `~/SDK/android` находятся Android SDK, Platform Tools, Build Tools и NDK. Для сборки используется Temurin JDK 21 из `~/SDK/jdk-21`. Для запуска подключите телефон с включённой отладкой по USB и подтвердите доступ. Эмулятор роль не устанавливает.
- `./setup.sh local --tags android-studio` устанавливает Android Studio в `~/Tools/android-studio`, добавляет ярлык GNOME с `ANDROID_HOME=~/SDK/android` и указывает путь к IDE уже установленному Flutter. При первом запуске завершите мастер настройки с существующим SDK. Для разработки на Flutter в IDE установите плагин Flutter и предложенный им Dart.
- Теги `fvm` и `java` устанавливают соответствующий инструмент с системными зависимостями. Тег `android` также устанавливает JDK. Тег `flutter-sdk` выполняет всю цепочку установки Flutter, включая FVM и Android SDK.
- Тег `flutter-packages` устанавливает системные зависимости сборки Linux и Chromium для Web. Для проверки запустите в каталоге Flutter-проекта `flutter run -d linux`, `flutter run -d chrome` или `flutter build apk --debug`.

Роль добавляет в `~/.bashrc` блок ANSIBLE FLUTTER. После обновления окружения перезапустите открытые терминалы редактора.
