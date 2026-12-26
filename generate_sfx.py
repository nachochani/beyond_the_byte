
import wave
import numpy as np

from pathlib import Path


ROOT = Path(__file__).resolve().parent
SFX_DIR = ROOT / "assets" / "audio" / "sfx"

SFX_DIR.mkdir(parents=True, exist_ok=True)

SAMPLE_RATE = 48000

rng = np.random.default_rng(42)


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def timeline(duration):

    return np.arange(
        int(SAMPLE_RATE * duration)
    ) / SAMPLE_RATE


def sine(t, frequency):

    return np.sin(
        2 * np.pi * frequency * t
    )


def sweep(t, start_freq, end_freq):

    duration = len(t) / SAMPLE_RATE

    rate = (
        end_freq - start_freq
    ) / duration

    phase = 2 * np.pi * (
        start_freq * t +
        0.5 * rate * t ** 2
    )

    return np.sin(phase)


def noise(t):

    return rng.uniform(
        -1, 1, len(t)
    )


def envelope(t, attack, release):

    duration = len(t) / SAMPLE_RATE

    fade_in = np.clip(
        t / max(attack, 0.001),
        0, 1
    )

    fade_out = np.clip(
        (duration - t) /
        max(release, 0.001),
        0, 1
    )

    return fade_in * fade_out


def lowpass(signal, frequency):

    alpha = 1 - np.exp(
        -2 * np.pi *
        frequency / SAMPLE_RATE
    )

    result = np.zeros_like(signal)

    previous = 0.0

    for i, sample in enumerate(signal):

        previous += alpha * (
            sample - previous
        )

        result[i] = previous

    return result


def save_sound(name, signal):

    peak = np.max(np.abs(signal))

    if peak > 0:

        signal = signal / peak

    signal = signal * 0.8

    signal = np.clip(signal, -1, 1)

    samples = (
        signal * 32767
    ).astype("<i2")

    path = SFX_DIR / f"{name}.wav"

    with wave.open(str(path), "wb") as f:

        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SAMPLE_RATE)
        f.writeframes(samples.tobytes())

    duration = len(signal) / SAMPLE_RATE

    print(
        f"Generado: {path.name}"
        f" ({duration:.2f}s)"
    )


# ==========================================
# DIGITAL PULSE
# ==========================================

def digital_pulse():

    t = timeline(0.45)

    signal = (
        sweep(t, 420, 950) * 0.65 +
        sine(t, 1400) * 0.15
    )

    signal *= np.exp(-7 * t)
    signal *= envelope(t, 0.015, 0.12)

    save_sound("digital_pulse", signal)


# ==========================================
# SOFT IMPACT
# ==========================================

def soft_impact():

    t = timeline(0.65)

    bass = sweep(t, 125, 45)

    texture = lowpass(
        noise(t), 450
    )

    signal = (
        bass * 0.8 +
        texture * 0.2
    )

    signal *= np.exp(-9 * t)
    signal *= envelope(t, 0.01, 0.2)

    save_sound("soft_impact", signal)


# ==========================================
# WHOOSH
# ==========================================

def whoosh():

    t = timeline(0.8)

    texture = lowpass(
        noise(t), 1800
    )

    signal = (
        texture * 0.85 +
        sweep(t, 180, 600) * 0.15
    )

    signal *= envelope(t, 0.35, 0.35)

    save_sound("whoosh", signal)


# ==========================================
# RETRO STARTUP
# ==========================================

def retro_startup():

    t = timeline(0.85)

    signal = (
        sweep(t, 180, 420) * 0.4 +
        sine(t, 120) * 0.15 +
        lowpass(noise(t), 850) * 0.15
    )

    signal *= envelope(t, 0.1, 0.4)

    save_sound("retro_startup", signal)


# ==========================================
# DIGITAL CONNECTION
# ==========================================

def digital_connection():

    t = timeline(0.35)

    signal = (
        sine(t, 880) * 0.6 +
        sine(t, 1320) * 0.25
    )

    signal *= np.exp(-12 * t)
    signal *= envelope(t, 0.01, 0.1)

    save_sound("digital_connection", signal)


# ==========================================
# ENERGY BUILDUP
# ==========================================

def energy_buildup():

    t = timeline(1.8)

    signal = (
        sweep(t, 100, 850) * 0.5 +
        sweep(t, 200, 1700) * 0.2 +
        lowpass(noise(t), 2000) * 0.3
    )

    signal *= envelope(t, 1.4, 0.15)

    save_sound("energy_buildup", signal)


# ==========================================
# ENERGY IMPACT
# ==========================================

def energy_impact():

    t = timeline(0.9)

    signal = (
        sweep(t, 160, 45) * 0.55 +
        sine(t, 660) * 0.15 +
        sine(t, 990) * 0.1 +
        lowpass(noise(t), 1200) * 0.2
    )

    signal *= np.exp(-6 * t)
    signal *= envelope(t, 0.015, 0.3)

    save_sound("energy_impact", signal)


# ==========================================
# CONNECTION CHIME
# ==========================================

def connection_chime():

    t = timeline(0.75)

    signal = np.zeros_like(t)

    notes = [
        (0.00, 659.25),
        (0.13, 880.00),
        (0.26, 1046.50)
    ]

    for start, frequency in notes:

        local_t = t - start

        active = local_t >= 0

        note_t = local_t[active]

        signal[active] += (
            sine(note_t, frequency) *
            np.exp(-8 * note_t) *
            np.clip(note_t / 0.015, 0, 1)
        )

    signal *= envelope(t, 0.01, 0.2)

    save_sound("connection_chime", signal)


# ==========================================
# NORDIC WIND
# ==========================================

def nordic_wind():

    t = timeline(4.2)

    # Viento grave y suave
    wind = lowpass(
        noise(t), 450
    )

    # Textura de aire frio
    air = lowpass(
        noise(t), 2800
    )

    air -= lowpass(air, 650)

    # Variaciones naturales de intensidad
    gusts = lowpass(
        noise(t), 1.5
    )

    gusts /= max(
        np.max(np.abs(gusts)),
        0.000001
    )

    gusts = 0.65 + 0.35 * gusts

    signal = (
        wind * 0.75 +
        air * 0.25
    )

    signal *= gusts

    # Entrada y salida progresivas
    signal *= envelope(
        t, 0.8, 1.2
    )

    save_sound("nordic_wind", signal)



# ==========================================
# GENERAR BIBLIOTECA
# ==========================================

if __name__ == "__main__":

    print("\n" + "=" * 50)
    print("BEYOND THE BYTE - SFX GENERATOR")
    print("=" * 50 + "\n")

    digital_pulse()
    soft_impact()
    whoosh()
    retro_startup()
    digital_connection()
    energy_buildup()
    energy_impact()
    connection_chime()
    nordic_wind()

    print("\n" + "=" * 50)
    print("BIBLIOTECA GENERADA CORRECTAMENTE")
    print("=" * 50)

    print(f"\nUbicacion: {SFX_DIR}")
