# pycmx
# (c) 2018 Jamie Hardt

import re
from collections import namedtuple
from typing import TextIO, List


from .util import collimate

StmtTitle = namedtuple("Title", ["title", "line_number"])
StmtFCM = namedtuple("FCM", ["drop", "line_number"])
StmtEvent = namedtuple("Event", ["event", "source", "channels", "trans",
                                 "trans_op", "source_in", "source_out",
                                 "record_in", "record_out", "format",
                                 "line_number"])
StmtAudioExt = namedtuple("AudioExt", ["audio3", "audio4", "line_number"])
StmtClipName = namedtuple("ClipName", ["name", "affect", "line_number"])
StmtSourceFile = namedtuple("SourceFile", ["filename", "line_number"])
StmtRemark = namedtuple("Remark", ["text", "line_number"])
StmtEffectsName = namedtuple("EffectsName", ["name", "line_number"])
StmtSourceUMID = namedtuple("Source", ["name", "umid", "line_number"])
StmtSplitEdit = namedtuple("SplitEdit", ["video", "magnitude", "line_number"])
StmtMotionMemory = namedtuple(
    "MotionMemory", ["source", "fps"])  # FIXME needs more fields
StmtUnrecognized = namedtuple("Unrecognized", ["content", "line_number"])


def parse_cmx3600_statements(file: TextIO) -> List[object]:
    """
    Return a list of every statement in the file argument.
    """
    lines = file.readlines()
    return [_parse_cmx3600_line(line.strip(), line_number)
            for (line_number, line) in enumerate(lines)]


def _edl_column_widths(event_field_length, source_field_length) -> List[int]:
    return [event_field_length, 2, source_field_length, 1,
            4, 2,  # chans
            4, 1,  # trans
            3, 1,  # trans op
            11, 1,
            11, 1,
            11, 1,
            11]

# def _edl_m2_column_widths():
#     return [2, # "M2"
#             3,3, #
#             8,8,1,4,2,1,4,13,3,1,1]


def _parse_cmx3600_line(line: str, line_number: int) -> object:
    """
    Parses a single CMX EDL line.

    :param line: A single EDL line.
    :param line_number: The index of this line in the file.
    """
    long_event_num_p = re.compile("^[0-9]{6} ")
    short_event_num_p = re.compile("^[0-9]{3} ")

    if line.startswith("TITLE:"):
        return _parse_title(line, line_number)
    elif line.startswith("FCM:"):
        return _parse_fcm(line, line_number)
    elif long_event_num_p.match(line) is not None:
        length_file_128 = sum(_edl_column_widths(6, 128))
        if len(line) < length_file_128:
            return _parse_long_standard_form(line, 32, line_number)
        else:
            return _parse_long_standard_form(line, 128, line_number)
    elif short_event_num_p.match(line) is not None:
        return _parse_standard_form(line, line_number)
    elif line.startswith("AUD"):
        return _parse_extended_audio_channels(line, line_number)
    elif line.startswith("*"):
        return _parse_remark(line[1:].strip(), line_number)
    elif line.startswith(">>> SOURCE"):
        return _parse_source_umid_statement(line, line_number)
    elif line.startswith("EFFECTS NAME IS"):
        return _parse_effects_name(line, line_number)
    elif line.startswith("SPLIT:"):
        return _parse_split(line, line_number)
    elif line.startswith("M2"):
        return _parse_motion_memory(line, line_number)
    else:
        return _parse_unrecognized(line, line_number)


def _parse_title(line, line_num) -> StmtTitle:
    title = line[6:].strip()
    return StmtTitle(title=title, line_number=line_num)


def _parse_fcm(line, line_num) -> StmtFCM:
    val = line[4:].strip()
    if val == "DROP FRAME":
        return StmtFCM(drop=True, line_number=line_num)
    else:
        return StmtFCM(drop=False, line_number=line_num)


def _parse_long_standard_form(line, source_field_length, line_number):
    return _parse_columns_for_standard_form(line, 6, source_field_length,
                                            line_number)


def _parse_standard_form(line, line_number):
    return _parse_columns_for_standard_form(line, 3, 8, line_number)


def _parse_extended_audio_channels(line, line_number):
    content = line.strip()
    if content == "AUD   3":
        return StmtAudioExt(audio3=True, audio4=False, line_number=line_number)
    elif content == "AUD   4":
        return StmtAudioExt(audio3=False, audio4=True, line_number=line_number)
    elif content == "AUD   3     4":
        return StmtAudioExt(audio3=True, audio4=True, line_number=line_number)
    else:
        return StmtUnrecognized(content=line, line_number=line_number)


def _parse_remark(line, line_number) -> object:
    if line.startswith("FROM CLIP NAME:"):
        return StmtClipName(name=line[15:].strip(), affect="from",
                            line_number=line_number)
    elif line.startswith("TO CLIP NAME:"):
        return StmtClipName(name=line[13:].strip(), affect="to",
                            line_number=line_number)
    elif line.startswith("SOURCE FILE:"):
        return StmtSourceFile(filename=line[12:].strip(),
                              line_number=line_number)
    else:
        return StmtRemark(text=line, line_number=line_number)


def _parse_effects_name(line, line_number) -> StmtEffectsName:
    name = line[16:].strip()
    return StmtEffectsName(name=name, line_number=line_number)


def _parse_split(line, line_number):
    split_type = line[10:21]
    is_video = False
    if split_type.startswith("VIDEO"):
        is_video = True

    split_mag = line[24:35]
    return StmtSplitEdit(video=is_video, magnitude=split_mag,
                         line_number=line_number)


def _parse_motion_memory(line, line_number):
    return StmtMotionMemory(source="", fps="")


def _parse_unrecognized(line, line_number):
    return StmtUnrecognized(content=line, line_number=line_number)


def _parse_columns_for_standard_form(line, event_field_length,
    source_field_length, line_number):
    """Parse a standard EDL event line into its components based on field lengths.
    
    Args:
        line: The EDL line to parse
        event_field_length: Length of the event number field (3 or 6)
        source_field_length: Length of the source field (8, 32 or 128)
        line_number: The line number in the original file
        
    Returns:
        StmtEvent: A named tuple containing all parsed fields from the EDL line
    """
    # Get the column widths for this format
    widths = _edl_column_widths(event_field_length, source_field_length)
    
    # Split the line into fields based on column widths
    fields = []
    pos = 0
    for w in widths:
        end = pos + w
        field = line[pos:end].strip()
        fields.append(field)
        pos = end
    
    # Extract all components from the fields
    event = fields[0]
    reel = fields[2]
    channels = fields[4] + fields[5]
    trans = fields[6]
    trans_op = fields[8]
    source_in = fields[10]
    source_out = fields[12]
    record_in = fields[14]
    record_out = fields[16]
    
    # The format field is optional, check if it exists
    fmt = None
    if len(fields) > 18:
        fmt = fields[18]
    
    return StmtEvent(
        event=event,
        source=reel,
        channels=channels,
        trans=trans,
        trans_op=trans_op,
        source_in=source_in,
        source_out=source_out,
        record_in=record_in,
        record_out=record_out,
        format=fmt,
        line_number=line_number
    )


def _parse_source_umid_statement(line, line_number):
    # trimmed = line[3:].strip()
    return StmtSourceUMID(name=None, umid=None, line_number=line_number)
