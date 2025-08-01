import os
import re
from tkinter import Tk, filedialog
from midi_generator import generate_midi
from gabc_parser import parse_gabc, log_notes_as_letters

def extract_metadata(gabc_text):
    """Extract 'name' and 'mode' fields from GABC metadata."""
    name_match = re.search(r'name:(.*?);', gabc_text)
    mode_match = re.search(r'mode:(.*?);', gabc_text)

    name = name_match.group(1).strip().title().replace("Æ", "Ae").replace("æ", "ae") if name_match else "Unknown"
    mode = mode_match.group(1).strip() if mode_match else "?"

    return f"{name} - Mode {mode}"

def get_unique_filename(directory, base_name, extension=".mid"):
    """Returns a unique filename by adding (1), (2), etc. if needed."""
    safe_name = f"{base_name}{extension}"
    counter = 1
    while os.path.exists(os.path.join(directory, safe_name)):
        safe_name = f"{base_name} ({counter}){extension}"
        counter += 1
    return os.path.join(directory, safe_name)

def main():
    # Prompt file dialog to select GABC file
    Tk().withdraw()
    filepath = filedialog.askopenfilename(filetypes=[("GABC Files", "*.gabc")])
    if not filepath:
        print("❌ No file selected.")
        return

    # Read GABC file
    with open(filepath, "r", encoding="utf-8") as f:
        gabc_text = f.read()

    # Parse metadata for output filename
    output_base_name = extract_metadata(gabc_text)

    # Parse GABC notes
    log_notes_as_letters(gabc_text)  # Optional debug output
    notes = parse_gabc(gabc_text)

    # Ensure output directory exists
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)

    # Generate unique filename
    output_path = get_unique_filename(output_dir, output_base_name)

    # Generate MIDI
    generate_midi(notes, output_file=output_path)

if __name__ == "__main__":
    main()
