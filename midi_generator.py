import subprocess
from midiutil import MIDIFile
from pydub import AudioSegment
import os

def generate_midi(notes, output_file="output.mid", tempo=60):
    """Generate a MIDI file and then convert it to MP3."""
    midi = MIDIFile(1)
    midi.addTrackName(0, 0, "Gregorian Chant")
    midi.addTempo(0, 0, tempo)
    midi.addProgramChange(0, 0, 0, 19)  # 🎹 Set instrument to Church Organ

    time = 0
    for pitch, duration in notes:
        if pitch == "rest":
            time += duration
            continue
        midi.addNote(0, 0, int(pitch), time, duration, 100)
        time += duration

    # Write MIDI
    with open(output_file, "wb") as f:
        midi.writeFile(f)
    print(f"✅ MIDI written: {output_file}")

    # Convert MIDI to WAV using FluidSynth
    sf2_path = "FluidR3_GM.sf2"
    wav_path = output_file.replace(".mid", ".wav")
    mp3_path = output_file.replace(".mid", ".mp3")

    subprocess.run([
        "fluidsynth", "-ni", sf2_path, output_file, "-F", wav_path, "-r", "44100"
    ], check=True)
    print(f"🎧 WAV created: {wav_path}")

    # Convert WAV to MP3 using pydub
    audio = AudioSegment.from_wav(wav_path)
    audio.export(mp3_path, format="mp3")
    print(f"🎶 MP3 exported: {mp3_path}")

    # Optional: clean up .mid and .wav
    os.remove(output_file)
    os.remove(wav_path)
