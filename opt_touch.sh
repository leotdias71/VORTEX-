#!/bin/bash
# === [PROTOCOLO_APURACAO_AUDIO_TERMUX] ===
play -n synth 0.5 sin 1000 2>/dev/null
export DISPLAY=:0
export LIBGL_ALWAYS_SOFTWARE=0
export MESA_GL_VERSION_OVERRIDE=3.0
export TURBO_X11=1
rm -rf $PREFIX/tmp/.X11-unix/* 2>/dev/null || true
mkdir -p $PREFIX/tmp/.X11-unix
export SDL_MOUSE_FOCUS_CLICKTHROUGH=1
export SDL_TOUCH_MOUSE_EVENTS=0
play -n synth 0.5 sin 1000 2>/dev/null
