#!/usr/bin/env bash
set -euo pipefail
# 4.5 je první s 16KB stránkami a na rozdíl od 4.7 jde ověřit v emulátoru
G=4.5.1; B=https://github.com/godotengine/godot/releases/download/${G}-stable
cd "$RUNNER_TEMP"; curl -fsSL -o g.zip $B/Godot_v${G}-stable_linux.x86_64.zip; curl -fsSL -o t.tpz $B/Godot_v${G}-stable_export_templates.tpz
unzip -q g.zip; mkdir -p ~/.local/share/godot/export_templates; unzip -q t.tpz -d t; mv t/templates ~/.local/share/godot/export_templates/${G}.stable; rm g.zip t.tpz
GD="$RUNNER_TEMP/Godot_v${G}-stable_linux.x86_64"; cd "$GITHUB_WORKSPACE"
"$ANDROID_HOME"/cmdline-tools/latest/bin/sdkmanager "platforms;android-36" "build-tools;36.1.0" >/dev/null || true
keytool -genkeypair -keystore "$RUNNER_TEMP/d.keystore" -storepass android -keypass android -alias androiddebugkey -keyalg RSA -dname CN=d 2>/dev/null
mkdir -p ~/.config/godot; for f in editor_settings-4.tres editor_settings-4.5.tres; do cat > ~/.config/godot/$f <<X
[gd_resource type="EditorSettings" format=3]

[resource]
export/android/android_sdk_path = "$ANDROID_HOME"
export/android/java_sdk_path = "$JAVA_HOME"
export/android/debug_keystore = "$RUNNER_TEMP/d.keystore"
export/android/debug_keystore_user = "androiddebugkey"
export/android/debug_keystore_pass = "android"
X
done
sed -i 's/^gradle_build\/use_gradle_build=.*/gradle_build\/use_gradle_build=true/; s/^gradle_build\/export_format=.*/gradle_build\/export_format=1/; s/^version\/name=/gradle_build\/min_sdk="24"\ngradle_build\/target_sdk="36"\nversion\/name=/' export_presets.cfg
"$GD" --headless --path . --import || true
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH="$RUNNER_TEMP/d.keystore" GODOT_ANDROID_KEYSTORE_RELEASE_USER=androiddebugkey GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD=android
"$GD" --headless --path . --install-android-build-template --export-release Android "$GITHUB_WORKSPACE/vystup-play/app.aab" 2>&1 | tail -80
test -s vystup-play/app.aab
