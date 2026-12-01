[app]

# (str) Title of your application
title = WHAT'S MY PROFIT?

# (str) Package name
package.name = whatsmyprofit

# (str) Package domain (needed for android/ios packaging)
package.domain = org.okonboy

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,db

# (str) Application versioning (method 1)
version = 0.1

# (str) Application versioning (method 2)
# version.regex = __version__ = ['"](.*)['"]
# version.filename = %(source.dir)s/main.py

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy

# (str) Presplash of the application
# presplash.filename = %(source.dir)s/data/presplash.png

# (str) Icon of the application
# icon.filename = %(source.dir)s/data/icon.png

# (str) Supported orientations (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (list) List of service to declare
#services = NAME:ENTRYPOINT_TO_PY,NAME2:ENTRYPOINT_TO_PY

#
# OSX Specific
#

#
# Android specific
#

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK will support.
android.minapi = 21

# (int) Android SDK version to use
#android.sdk = 20

# (str) Android NDK version to use
#android.ndk = 25b

# (bool) Use --private data storage (True) or --dir public storage (False)
#android.private_storage = True

# (str) Android entry point, default is ok for Kivy-based app
#android.entrypoint = org.kivy.android.PythonActivity

# (list) List of Java .jar files to add to the build
#android.add_jars = foo.jar,bar.jar

# (list) List of Java files to add to the android project (can be str or a list of strings)
#android.add_src =

# (list) Android AAR archives to add
#android.add_aar =

# (list) Gradle dependencies to add
#android.gradle_dependencies =

# (bool) Copy library instead of making a libpymodules.so
#android.copy_libs = 1

# (str) The Android arch to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
# In default mood, arm64-v8a is preferred, but you can also change it to armeabi-v7a
android.archs = arm64-v8a

# (bool) enables Android auto backup feature (Android API >=23)
android.allow_backup = True

#
# Python for android (p4a) specific
#

# (str) python-for-android branch to use, defaults to master
p4a.branch = master

# (str) python-for-android git clone directory (or url)
#p4a.url =

# (str) python-for-android fork to use
#p4a.fork = pythonforandroid

# (str) python-for-android bootstrap to use. Will be automatically picked up if not specified in app requirements
#p4a.bootstrap = sdl2

# (str) The directory where python-for-android is installed
#p4a.local_recipes =

# (str) Filename to use for storing the presplash image
#p4a.presplash_filename =

# (str) Color to use for presplash screen background (will be in #RRGGBB or #AARRGGBB format)
#p4a.presplash_color = #0E542E

# (list) Arrows to indicate allowed orientations (portrait, landscape, portrait-reverse, landscape-reverse)
#p4a.allowed_orientations = portrait

# (bool) Whether to load custom Cython modules
#p4a.enable_cython = 0

# (str) Extra arguments to pass to ./distribute.py
#p4a.extra_args =

#
# iOS specific
#

# (str) Path to a custom kivy ios folder
#ios.kivy_ios_dir = ../kivy-ios
#osx.kivy_ios_dir = ../kivy-ios

# (str) Binary version to accept when loading kivy-ios version file
#ios.kivy_ios_branch = master

# (bool) Whether or not to sign the code
#ios.codesign.allowed = false

# (str) Name of the certificate to use for signing the debug version
#ios.codesign.debug = "iPhone Developer: <lastname> <firstname> (<hexstring>)"

# (str) Name of the certificate to use for signing the release version
#ios.codesign.release = %(ios.codesign.debug)s

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = no, 1 = yes)
warn_on_root = 1

# (str) Path to build artifact storage, relative to current directory
#build_dir = ./.buildozer

# (str) Path to build output (i.e. apk, aab) storage
#bin_dir = ./bin
