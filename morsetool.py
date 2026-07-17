#!/usr/bin/env python3
"""morsetool — Morse code encode, decode, and play. Zero dependencies, pure Python stdlib."""

from __future__ import annotations

import argparse
import json
import math
import struct
import sys
import wave

# ITU Morse code dictionary
MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.",
    "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..",
    "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
    "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
    ".": ".-.-.-", ",": "--..--", "?": "..--..", "'": ".----.",
    "!": "-.-.--", "/": "-..-.", "(": "-.--.", ")": "-.--.-",
    "&": ".-...", ":": "---...", ";": "-.-.-.", "=": "-...-",
    "+": ".-.-.", "-": "-....-", "_": "..--.-", '"': ".-..-.",
    "$": "...-..-", "@": ".--.-.",
}
REVERSE_MORSE = {v: k for k, v in MORSE.items()}


def encode_text(text):
    """Encode ASCII text to Morse code. Words separated by /, letters by space."""
    result = []
    for word in text.upper().split():
        letters = []
        for char in word:
            if char in MORSE:
                letters.append(MORSE[char])
        if letters:
            result.append(" ".join(letters))
    return " / ".join(result)


def decode_morse(morse_str):
    """Decode Morse code to text."""
    morse_str = morse_str.strip()
    # Normalize: 3+ spaces to word separator, 1-2 spaces to letter separator
    words = morse_str.split("/")
    result = []
    for word in words:
        word = word.strip()
        if not word:
            continue
        # Split letters by single spaces (also handle double-space as letter separator)
        letters = word.split()
        decoded = []
        for symbol in letters:
            if symbol in REVERSE_MORSE:
                decoded.append(REVERSE_MORSE[symbol])
        if decoded:
            result.append("".join(decoded))
    return " ".join(result)


def generate_morse_wav(text, wpm=20, freq=800, sample_rate=8000):
    """Generate WAV audio bytes of Morse code.

    Timing (ITU standard):
      dit = 1 unit, dah = 3 units
      intra-letter gap = 1 unit
      inter-letter gap = 3 units
      inter-word gap = 7 units

    WPM based on PARIS standard: 1 unit = 1.2 / WPM seconds
    """
    unit_duration = 1.2 / wpm  # seconds per dit
    dit_samples = int(unit_duration * sample_rate)
    dah_samples = int(3 * unit_duration * sample_rate)
    intra_gap = int(unit_duration * sample_rate)
    inter_letter_gap = int(3 * unit_duration * sample_rate)
    inter_word_gap = int(7 * unit_duration * sample_rate)

    samples = []
    angular_freq = 2.0 * math.pi * freq / sample_rate

    def add_tone(duration_samples):
        for i in range(duration_samples):
            val = int(16000.0 * math.sin(angular_freq * i))
            samples.append(val)

    def add_silence(duration_samples):
        for i in range(duration_samples):
            samples.append(0)

    morse_text = encode_text(text)
    words = morse_text.split(" / ")

    for wi, word in enumerate(words):
        letters = word.split()
        for li, letter in enumerate(letters):
            for si, symbol in enumerate(letter):
                if symbol == ".":
                    add_tone(dit_samples)
                else:  # "-"
                    add_tone(dah_samples)
                if si < len(letter) - 1:
                    add_silence(intra_gap)
            if li < len(letters) - 1:
                add_silence(inter_letter_gap)
        if wi < len(words) - 1:
            add_silence(inter_word_gap)

    # Convert to bytes (16-bit signed PCM, little-endian)
    raw_bytes = b"".join(struct.pack("<h", max(-32767, min(32767, s)))
                         for s in samples)

    # Build WAV
    import io
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(raw_bytes)
    return buf.getvalue()


def cmd_encode(args):
    """Encode text to Morse code."""
    if args.text == "-":
        text = sys.stdin.read().strip()
    else:
        text = args.text
    result = encode_text(text)
    if args.format == "json":
        print(json.dumps({"input": text, "morse": result}))
    else:
        print(result)


def cmd_decode(args):
    """Decode Morse code to text."""
    if args.morse == "-":
        morse = sys.stdin.read().strip()
    else:
        morse = args.morse
    result = decode_morse(morse)
    if args.format == "json":
        print(json.dumps({"input": morse, "text": result}))
    else:
        print(result)


def cmd_play(args):
    """Generate WAV audio of Morse code."""
    if args.text == "-":
        text = sys.stdin.read().strip()
    else:
        text = args.text

    wav_data = generate_morse_wav(text, wpm=args.wpm, freq=args.freq)

    if args.output:
        with open(args.output, "wb") as f:
            f.write(wav_data)
        if args.format == "json":
            print(json.dumps({"file": args.output, "size": len(wav_data)}))
        else:
            print(f"WAV written to {args.output} ({len(wav_data)} bytes)")
    else:
        sys.stdout.buffer.write(wav_data)


def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=["text", "json"], default="text",
                        help="Output format (default: text)")

    p = argparse.ArgumentParser(
        description="morsetool — Morse code encode, decode, and play. Zero deps."
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sp_encode = sub.add_parser("encode", parents=[common],
                               help="Encode text to Morse code")
    sp_encode.add_argument("text", help="Text to encode (use - for stdin)")

    sp_decode = sub.add_parser("decode", parents=[common],
                               help="Decode Morse code to text")
    sp_decode.add_argument("morse", help="Morse code to decode (use - for stdin)")

    sp_play = sub.add_parser("play", parents=[common],
                             help="Generate WAV audio of Morse code")
    sp_play.add_argument("text", help="Text to play (use - for stdin)")
    sp_play.add_argument("--wpm", type=int, default=20,
                         help="Words per minute (default: 20)")
    sp_play.add_argument("--freq", type=int, default=800,
                         help="Tone frequency in Hz (default: 800)")
    sp_play.add_argument("--output", help="Output WAV file (default: stdout)")

    args = p.parse_args()

    if args.cmd == "encode":
        cmd_encode(args)
    elif args.cmd == "decode":
        cmd_decode(args)
    elif args.cmd == "play":
        cmd_play(args)


if __name__ == "__main__":
    main()
