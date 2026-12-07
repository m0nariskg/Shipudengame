НАСЛЕДИЕ ШИНОБИ — проект Android/Kivy

Файлы:
- main.py       — игровой код с заставкой Beknur Game Studio
- game_data.py  — данные игры
- buildozer.spec — настройки сборки Android

Сборка APK (Linux):
1. Установить Python, Java JDK, Android SDK/NDK и Buildozer.
2. В этой папке выполнить:
   pip install --upgrade pip
   pip install buildozer cython
   buildozer -v android debug
3. APK появится в папке bin/.

Минимальная версия Android в настройках: Android 10 (API 29).
Заставка Beknur Game Studio отображается около 2 секунд.

Автоматическая сборка через GitHub Actions:
1. Создайте пустой репозиторий GitHub и загрузите в него содержимое этой папки.
2. Откройте вкладку Actions.
3. Запустите workflow «Build Android APK» через Run workflow (или сделайте push в main).
4. После успешной сборки откройте запуск workflow и скачайте Artifact «shinobi-debug-apk».

Примечание: APK не включён в этот архив. В текущей среде отсутствуют Android SDK/NDK и Buildozer, а доступ к сети для их установки закрыт.
