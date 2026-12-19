#!/bin/sh
# Snap launcher: route ALSA (used by PortAudio) to the PulseAudio/PipeWire server
# that the audio-playback interface gives access to, then start the app.
case "$(uname -m)" in
    aarch64) TRIPLET=aarch64-linux-gnu ;;
    *)       TRIPLET=x86_64-linux-gnu ;;
esac
ALSA_LIB="$SNAP/usr/lib/$TRIPLET/alsa-lib"

if [ -z "$PULSE_SERVER" ] && [ -S "/run/user/$(id -u)/pulse/native" ]; then
    export PULSE_SERVER="unix:/run/user/$(id -u)/pulse/native"
fi

CONF="$SNAP_USER_DATA/.asound.conf"
cat > "$CONF" <<EOF
<$SNAP/usr/share/alsa/alsa.conf>
pcm_type.pulse { lib "$ALSA_LIB/libasound_module_pcm_pulse.so" }
ctl_type.pulse { lib "$ALSA_LIB/libasound_module_ctl_pulse.so" }
pcm.!default { type pulse fallback "sysdefault" hint { show on description "PulseAudio / PipeWire" } }
ctl.!default { type pulse fallback "sysdefault" }
EOF
export ALSA_CONFIG_PATH="$CONF"
export LD_LIBRARY_PATH="$SNAP/usr/lib/$TRIPLET:$SNAP/usr/lib/$TRIPLET/pulseaudio:${LD_LIBRARY_PATH:-}"
export BOTTLEBEATS_HOME="$SNAP_USER_DATA"

exec "$SNAP/opt/bottlebeats/BottleBeats" "$@"
