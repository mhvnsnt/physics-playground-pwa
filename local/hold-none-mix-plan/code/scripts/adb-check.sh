#!/bin/sh
# scrcpy / ADB phone-mirror check. Reports what is present; it does NOT
# claim a device is connected, and it never touches a device by itself.
# scrcpy is free, open-source (Apache-2.0), no root, no app on the phone.
# Full mirror still needs: a real Android phone, USB debugging on, and the
# user tapping Allow on the phone's trust prompt. None of that exists on
# this VM, so a "device" result here would be a lie -- this script only
# reports tool presence.
echo "adb: $(command -v adb || echo NOT-FOUND)"
echo "scrcpy: $(command -v scrcpy || echo NOT-FOUND)"
if command -v adb >/dev/null 2>&1; then
  echo "--- adb devices (authorised devices only count) ---"
  adb devices
else
  echo "No adb here: install Android Platform Tools on the machine that will mirror the phone, then run: adb devices"
fi
echo "Next phone step (on that machine, not here): enable USB debugging, plug in with a data cable, tap Allow, then run: scrcpy"
