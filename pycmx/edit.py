# pycmx
# (c) 2018 Jamie Hardt

from .transition import Transition
from .channel_map import ChannelMap
# from .parse_cmx_statements import StmtEffectsName

from typing import Optional


class Edit:
    """
    An individual source-to-record operation, with a source roll, source and
    recorder timecode in and out, a transition and channels.
    """

    def __init__(self, edit_statement, audio_ext_statement,
        clip_name_statement, source_file_statement, trans_name_statement=None):
        self._edit_statement = edit_statement
        self._audio_ext_statement = audio_ext_statement
        self._clip_name_statement = clip_name_statement
        self._source_file_statement = source_file_statement
        self._trans_name_statement = trans_name_statement

    @property
    def line_number(self) -> int:
        """
        Get the line number for the "standard form" statement associated with
        this edit. Line numbers a zero-indexed, such that the
        "TITLE:" record is line zero.
        """
        return self._edit_statement.line_number

    @property
    def channels(self) -> ChannelMap:
        """
        Get the :obj:`ChannelMap` object associated with this Edit.
        """
        return ChannelMap.from_audio_ext_statement(self._audio_ext_statement)

    @property
    def transition(self) -> Transition:
        """
        Get the :obj:`Transition` object associated with this edit.
        """
        return Transition.from_edit_statement(self._edit_statement)

    @property
    def source_in(self) -> str:
        """
        Get the source in timecode.
        """
        return self._edit_statement.source_in

    @property
    def source_out(self) -> str:
        """
        Get the source out timecode.
        """
        return self._edit_statement.source_out

    @property
    def record_in(self) -> str:
        """
        Get the record in timecode.
        """
        return self._edit_statement.record_in

    @property
    def record_out(self) -> str:
        """
        Get the record out timecode.
        """
        return self._edit_statement.record_out

    @property
    def source(self) -> str:
        """
        Get the source column. This is the 8, 32 or 128-character string on the
        event record line, this usually references the tape name of the source.
        """
        return self._edit_statement.source

    @property
    def black(self) -> bool:
        """
        Black video or silence should be used as the source for this event.
        """
        return self.source.strip().upper() == "BL"

    @property
    def aux_source(self) -> bool:
        """
        An auxiliary source is the source of this event.
        """
        return self.source.strip().upper() == "AX"

    @property
    def source_file(self) -> Optional[str]:
        """
        Get the source file, as attested by a "* SOURCE FILE" remark on the
        EDL. This will return None if the information is not present.
        """
        return self._source_file_statement.source_file if self._source_file_statement else None

    @property
    def clip_name(self) -> Optional[str]:
        """
        Get the clip name, as attested by a "* FROM CLIP NAME" or "* TO CLIP
        NAME" remark on the EDL. This will return None if the information is
        not present.
        """
        return self._clip_name_statement.clip_name if self._clip_name_statement else None
