[app]
title = LA Midnight: JDM 2001
package.name = lamidnight
package.domain = org.dzetsina
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,wav,json
version = 0.1
requirements = python3,kivy
orientation = portrait
icon.filename = %(source.dir)s/icon.png
android.permissions = INTERNET
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
