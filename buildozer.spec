
[app]

title = Beknur Game Studio
package.name = beknurgame
package.domain = org.beknur

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,json,txt
version = 1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.minapi = 29
android.api = 35
android.build_tools_version = 35.0.0
android.archs = arm64-v8a, armeabi-v7a
android.permissions = INTERNET

[buildozer]

log_level = 2
warn_on_root = 1
