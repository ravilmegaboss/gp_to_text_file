import guitarpro
from collections import OrderedDict

def midi_to_note_name(midi_number):
    note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    note_index = midi_number % 12
    octave = midi_number // 12 - 1
    return f"{note_names[note_index]}{octave}"

def duration_to_string(duration):
    value = duration.value
    is_dotted = duration.isDotted
    dot_str = " Dotted" if is_dotted else ""
    if value == 1:
        return "Whole" + dot_str
    elif value == 2:
        return "Half" + dot_str
    elif value == 4:
        return "Quarter" + dot_str
    elif value == 8:
        return "Eighth" + dot_str
    elif value == 16:
        return "Sixteenth" + dot_str
    elif value == 32:
        return "Thirty-second" + dot_str
    elif value == 64:
        return "Sixty-fourth" + dot_str
    else:
        return f"{value}" + dot_str

def process_gp5_file(input_file_path, output_file_path):
    song = guitarpro.parse(input_file_path)
    output_lines = []
    beat_counter = 1

    for track in song.tracks:
        if len(track.strings) != 6 or track.isPercussionTrack:
            print(f"Skipping {track.name}")
            continue

        print(f"processing {track.name}")
        open_string_notes = [string.value for string in track.strings]

        for measure in track.measures:
            measure_number = measure.number
            time_signature = measure.header.timeSignature
            time_sig_str = f"{time_signature.numerator}/{time_signature.denominator.value}"

            all_beats = []
            for voice in measure.voices:
                for beat in voice.beats:
                    all_beats.append(beat)
            all_beats.sort(key=lambda b: b.start)

            for beat in all_beats:
                dur_str = duration_to_string(beat.duration)
                notes_list = []

                for note in beat.notes:
                    string_number = note.string
                    open_string_midi = open_string_notes[string_number - 1]
                    midi_number = open_string_midi + note.value
                    note_name = midi_to_note_name(midi_number)
                    notes_list.append((note_name, string_number))

                if len(notes_list) == 0:
                    continue
                elif len(notes_list) == 1:
                    note_name, string_number = notes_list[0]
                    notes_str = f"({note_name}, {string_number})"
                else:
                    inner_str = "; ".join([f"[{note_name}, {string_num}]" for note_name, string_num in notes_list])
                    notes_str = f"([{inner_str}])"

                output_line = f"{beat_counter}. ({dur_str}, {notes_str}, {time_sig_str}, {measure_number});"
                output_lines.append(output_line)
                beat_counter += 1

    with open(output_file_path, 'w', encoding='utf-8') as output_file:
        for line in output_lines:
            output_file.write(line + '\n')

if __name__ == "__main__":
    input_file = "dod.gp5"
    output_file = "output.txt"
    process_gp5_file(input_file, output_file)
    print(f"Result saved in {output_file}")