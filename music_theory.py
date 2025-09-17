# music_theory.py

# A dictionary to map note names to their base MIDI number (in octave 0)
# This provides a reference point. C is 0, C# is 1, etc.
NOTE_MAP = {
    'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5,
    'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11
}

# Scale definitions based on intervals (in semitones from the root)
# W = Whole step (2), H = Half step (1)
SCALE_INTERVALS = {
    'major':      [0, 2, 4, 5, 7, 9, 11],  # W-W-H-W-W-W-H
    'natural_minor': [0, 2, 3, 5, 7, 8, 10],  # W-H-W-W-H-W-W
    'harmonic_minor':[0, 2, 3, 5, 7, 8, 11],  # W-H-W-W-H-WH-H
    'major_pentatonic': [0, 2, 4, 7, 9],       # W-W-m3-W
    'minor_pentatonic': [0, 3, 5, 7, 10]       # m3-W-W-m3
}

def get_scale_notes(root_note='C', scale_type='major', num_octaves=7):
    """
    Generates a list of all valid MIDI notes for a given key and scale.

    Args:
        root_note (str): The root note of the scale (e.g., 'C', 'G#').
        scale_type (str): The type of scale (e.g., 'major', 'minor_pentatonic').
        num_octaves (int): How many octaves of notes to generate.

    Returns:
        list: A sorted list of MIDI note numbers in the specified scale.
    """
    if root_note not in NOTE_MAP:
        raise ValueError(f"Unknown root note: {root_note}")
    if scale_type not in SCALE_INTERVALS:
        raise ValueError(f"Unknown scale type: {scale_type}")

    root_midi = NOTE_MAP[root_note]
    intervals = SCALE_INTERVALS[scale_type]

    scale_notes = []
    for octave in range(num_octaves):
        octave_start_note = 12 * octave
        for interval in intervals:
            scale_notes.append(octave_start_note + root_midi + interval)

    return sorted(list(set(scale_notes)))

def quantize_pitch(pitch, scale_notes):
    """
    Snaps a given MIDI pitch to the nearest note in a provided scale.

    Args:
        pitch (int): The original MIDI pitch.
        scale_notes (list): A list of valid MIDI notes for a scale.

    Returns:
        int: The new pitch, quantized to the scale.
    """
    if not scale_notes:
        return pitch

    # Find the note in the scale with the smallest absolute difference
    closest_note = min(scale_notes, key=lambda x: abs(x - pitch))
    return closest_note

if __name__ == '__main__':
    # --- Example Usage ---
    # Generate the C Major scale notes
    c_major_notes = get_scale_notes('C', 'major')
    print(f"Notes in C Major: {c_major_notes}")

    # Generate the A minor pentatonic scale notes
    a_minor_pent_notes = get_scale_notes('A', 'minor_pentatonic')
    print(f"Notes in A Minor Pentatonic: {a_minor_pent_notes}")

    # Quantize a random pitch to C major
    original_pitch = 61 # C#4
    quantized_pitch = quantize_pitch(original_pitch, c_major_notes)
    print(f"Original pitch {original_pitch} quantized to C Major is {quantized_pitch}") # Should be 60 (C4) or 62 (D4)

    original_pitch = 63 # D#4
    quantized_pitch = quantize_pitch(original_pitch, c_major_notes)
    print(f"Original pitch {original_pitch} quantized to C Major is {quantized_pitch}") # Should be 62 (D4) or 64 (E4)
