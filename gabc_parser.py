import re

# Clef pitch maps for Gregorian notation
CLEF_PITCH_MAPS = {
    "c1": {'a': 40, 'b': 41, 'c': 42, 'd': 43, 'e': 44, 'f': 45, 'g': 46, 'h': 47, 'i': 48, 'j': 49, 'k': 50, 'l': 51, 'm': 52},
    "c2": {'a': 43, 'b': 44, 'c': 45, 'd': 46, 'e': 47, 'f': 48, 'g': 49, 'h': 50, 'i': 51, 'j': 52, 'k': 53, 'l': 54, 'm': 55},
    "c3": {'a': 46, 'b': 47, 'c': 48, 'd': 49, 'e': 50, 'f': 51, 'g': 52, 'h': 53, 'i': 54, 'j': 55, 'k': 56, 'l': 57, 'm': 58},
    "c4": {'a': 45, 'b': 47, 'c': 48, 'd': 50, 'e': 52, 'f': 53, 'g': 55, 'h': 57, 'i': 59, 'j': 60, 'k': 62, 'l': 64, 'm': 65},
    "f1": {'a': 35, 'b': 36, 'c': 37, 'd': 38, 'e': 39, 'f': 40, 'g': 41, 'h': 42, 'i': 43, 'j': 44, 'k': 45, 'l': 46, 'm': 47},
    "f2": {'a': 38, 'b': 39, 'c': 40, 'd': 41, 'e': 42, 'f': 43, 'g': 44, 'h': 45, 'i': 46, 'j': 47, 'k': 48, 'l': 49, 'm': 50},
    "f3": {'a': 41, 'b': 42, 'c': 43, 'd': 44, 'e': 45, 'f': 46, 'g': 47, 'h': 48, 'i': 49, 'j': 50, 'k': 51, 'l': 52, 'm': 53},
    "f4": {'a': 44, 'b': 45, 'c': 46, 'd': 47, 'e': 48, 'f': 49, 'g': 50, 'h': 51, 'i': 52, 'j': 53, 'k': 54, 'l': 55, 'm': 56},
}

def compute_gabc_pitch_map(clef_type, clef_line):
    key = f"{clef_type}{clef_line}"
    if key not in CLEF_PITCH_MAPS:
        raise ValueError(f"Unsupported clef: {key}")
    return CLEF_PITCH_MAPS[key]

def parse_gabc(gabc_string):
    clef_match = re.search(r'\((c|f)(\d)\)', gabc_string)
    if not clef_match:
        raise ValueError("No clef found in GABC input.")
    clef_type, clef_line = clef_match.groups()
    pitch_map = compute_gabc_pitch_map(clef_type, int(clef_line))

    # Remove clef from string to avoid parsing as a note group
    gabc_string = gabc_string.replace(f"({clef_type}{clef_line})", "", 1)

    notes = []
    gabc_string = gabc_string.replace('(::)', '(rest1)').replace('(;)', '(rest0.5)')
    note_groups = re.findall(r'\(([^)]+)\)', gabc_string)

    for group in note_groups:
        if group.startswith("rest"):
            rest_duration = 1.0 if "1" in group else 0.5
            notes.append(("rest", rest_duration))
            continue

        flattened_notes = set()
        stored_ix = None
        i = 0
        while i < len(group):
            char = group[i].lower()

            if char in ['!', 'v', ':', '~', 'w']:
                i += 1
                continue

            if i + 1 < len(group) and group[i + 1].lower() == 'x':
                flattened_notes.add(char)
                if char == 'i':
                    stored_ix = pitch_map[char] - 1
                i += 2
                continue

            if char in pitch_map:
                midi = stored_ix if char == 'i' and stored_ix is not None else pitch_map[char]
                if char in flattened_notes and not (char == 'i' and stored_ix is not None):
                    midi -= 1

                # ✅ Start with base noteDuration
                noteDuration = 0.55

                # Check for duration modifiers
                j = i + 1
                while j < len(group):
                    if group[j] == "'":
                        noteDuration += 0.25
                    elif group[j] in ['.', '_']:
                        noteDuration += 1.0
                    else:
                        break
                    j += 1

                notes.append((midi, noteDuration))
                i = j
            else:
                i += 1

    return notes


def log_notes_as_letters(gabc_string):
    clef_match = re.search(r'\((c|f)(\d)\)', gabc_string)
    if not clef_match:
        raise ValueError("No clef found in GABC input.")
    clef_type, clef_line = clef_match.groups()
    pitch_map = compute_gabc_pitch_map(clef_type, int(clef_line))
    # Remove clef from string to avoid parsing as a note group
    gabc_string = gabc_string.replace(f"({clef_type}{clef_line})", "", 1)


    output = []
    gabc_string = gabc_string.replace('(::)', '(rest1)').replace('(;)', '(rest0.5)')
    note_groups = re.findall(r'\(([^)]+)\)', gabc_string)

    for group in note_groups:
        if group.startswith("rest"):
            output.append("rest")
            continue

        flattened_notes = set()
        stored_ix = None
        i = 0
        while i < len(group):
            char = group[i].lower()

            if char in ['!', 'v', ':', '~', 'w']:
                i += 1
                continue

            if i + 1 < len(group) and group[i + 1].lower() == 'x':
                flattened_notes.add(char)
                if char == 'i':
                    stored_ix = pitch_map[char] - 1
                output.append(f"{char}b")
                i += 2
                continue

            if char in pitch_map:
                if char == 'i' and stored_ix is not None:
                    output.append("ib")
                elif char in flattened_notes:
                    output.append(f"{char}b")
                else:
                    output.append(char)
                i += 1
            else:
                i += 1

    print("📝 Note Sequence:")
    print(" ".join(output))
