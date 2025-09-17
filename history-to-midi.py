#/usr/bin/env python3

import argparse
import os
from urllib.parse import urlparse
from midiutil import MIDIFile
from datetime import datetime
import random
import time
from music_theory import get_scale_notes, quantize_pitch, SCALE_INTERVALS

# --- Musical Configuration ---
ALLOWED_DURATIONS = [0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4] # In beats (16th, 8th, dotted 8th, quarter, etc.)

# --- Technical Configuration ---
NOTE_MAPPING_RANGE = (48, 84)  # MIDI notes C3 to C6
DEFAULT_BPM = 120
DEFAULT_KEY = 'C'
DEFAULT_SCALE = 'major_pentatonic'
VELOCITY_BASE = 80 # Base note velocity
VELOCITY_MODULATION = 20 # How much visit count affects velocity
OUTPUT_FILENAME = "browser_history.mid"

def fetch_history_from_file(filename):
    """
    Fetches browsing history from a text file (one URL per line).
    Generates synthetic timestamps and visit counts for demonstration.

    Args:
        filename (str): The path to the input text file.

    Returns:
        list: A list of tuples, where each tuple contains (visit_time, url, visit_count).
    """
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Input file not found: {filename}")

    history_data = []
    current_time = time.time() # Start from now
    
    with open(filename, 'r') as f:
        urls = f.readlines()

    for i, url in enumerate(urls):
        url = url.strip()
        if not url:
            continue

        # Simulate timestamps: each event is 1 to 10 seconds after the last
        visit_time = current_time + (i * random.randint(1, 10))

        # Simulate visit counts: random number between 1 and 50
        visit_count = random.randint(1, 50)

        history_data.append((visit_time, url, visit_count))
        
    return history_data


def map_data_to_midi(history_data, bpm, scale_notes):
    """
    Maps browsing history data to a 4-voice MIDI sequence.

    Args:
        history_data (list): The list of (timestamp, url, visit_count) tuples.
        bpm (int): Beats per minute for the sequence.
        scale_notes (list): A list of allowed MIDI notes for quantization.

    Returns:
        MIDIFile: A MIDIFile object ready to be written to a file.
    """
    num_voices = 4
    midi_file = MIDIFile(num_voices, removeDuplicates=True)
    
    for i in range(num_voices):
        midi_file.addTrackName(i, 0, f"Voice {i+1}")
        midi_file.addTempo(i, 0, bpm)

    if not history_data:
        print("No history data to process.")
        return midi_file

    # Sort by timestamp to ensure chronological processing
    history_data.sort(key=lambda x: x[0])

    first_event_time = history_data[0][0]
    last_time = first_event_time
    
    # Normalize visit counts for velocity mapping
    max_visit_count = max(item[2] for item in history_data) if history_data else 1
    if max_visit_count == 0: max_visit_count = 1

    for timestamp, url, visit_count in history_data:
        try:
            parsed_url = urlparse(url)
            domain = parsed_url.netloc
            path = parsed_url.path
        except Exception:
            continue # Skip malformed URLs

        # --- Musical Mapping Logic ---

        # 1. Assign to a voice (track) based on domain hash
        voice_index = hash(domain) % num_voices

        # 2. Determine Pitch based on URL components
        note_range_size = NOTE_MAPPING_RANGE[1] - NOTE_MAPPING_RANGE[0]
        base_note = NOTE_MAPPING_RANGE[0] + (abs(hash(domain)) % (note_range_size // 2))
        path_shift = len(path) % 12 # Chromatic shift based on path length
        pitch = base_note + path_shift
        
        pitch = max(NOTE_MAPPING_RANGE[0], min(NOTE_MAPPING_RANGE[1], pitch))

        # Quantize the pitch to the selected scale
        pitch = quantize_pitch(pitch, scale_notes)

        # 3. Determine Start Time and Duration based on timestamps
        time_since_first_event = timestamp - first_event_time
        time_delta = timestamp - last_time
        
        # Convert time delta to musical time (beats)
        time_to_beats = (bpm / 60) * 0.5 # Speed up the timeline a bit

        # Quantize Start Time to the nearest 16th note
        raw_start_beat = (timestamp - first_event_time) * time_to_beats
        start_beat = round(raw_start_beat * 4) / 4

        # Quantize Duration to the nearest allowed musical duration
        raw_duration_beats = time_delta * time_to_beats
        duration_beats = min(ALLOWED_DURATIONS, key=lambda x: abs(x - raw_duration_beats))


        # 4. Determine Velocity (loudness) based on visit count
        normalized_visits = visit_count / max_visit_count
        velocity = int(VELOCITY_BASE + (normalized_visits * VELOCITY_MODULATION))
        velocity = max(0, min(127, velocity))

        # Add the note to the MIDI track
        midi_file.addNote(
            track=voice_index,
            channel=0,
            pitch=pitch,
            time=start_beat,
            duration=duration_beats,
            volume=velocity
        )
        
        last_time = timestamp

    return midi_file

def main():
    """Main function to parse arguments and run the script."""
    parser = argparse.ArgumentParser(
        description="Convert a file of URLs into a polyphonic MIDI sequence.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        'input_file',
        help="Path to a text file containing one URL per line."
    )
    parser.add_argument(
        '--bpm',
        type=int,
        default=DEFAULT_BPM,
        help=f"Set the tempo in beats per minute (BPM). Default is {DEFAULT_BPM}."
    )
    parser.add_argument(
        '--key',
        type=str,
        default=DEFAULT_KEY,
        help=f"Set the musical key (e.g., C, G#, Bb). Default is {DEFAULT_KEY}."
    )
    parser.add_argument(
        '--scale',
        choices=SCALE_INTERVALS.keys(),
        default=DEFAULT_SCALE,
        help=f"Set the musical scale. Default is {DEFAULT_SCALE}."
    )
    args = parser.parse_args()

    print(f"Starting process for {args.input_file}")
    print(f"Key: {args.key}, Scale: {args.scale}, BPM: {args.bpm}")

    try:
        # Step 1: Generate the scale notes based on user input
        print("Generating musical scale...")
        scale_notes = get_scale_notes(args.key, args.scale, num_octaves=8)

        # Step 2: Fetch the data from the file
        print("Fetching history data from file...")
        history_data = fetch_history_from_file(args.input_file)
        print(f"Found {len(history_data)} history entries.")

        # Step 3: Map data to MIDI
        print("Composing MIDI sequence...")
        midi_sequence = map_data_to_midi(history_data, args.bpm, scale_notes)

        # Step 4: Write the MIDI file
        with open(OUTPUT_FILENAME, "wb") as output_file:
            midi_sequence.writeFile(output_file)
        
        print("\n----------------------------------------------------")
        print(f"Success! MIDI file created: {OUTPUT_FILENAME}")
        print("----------------------------------------------------")

    except (ValueError, FileNotFoundError, NotImplementedError) as e:
        print(f"\nError: {e}")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")

if __name__ == '__main__':
    main()
