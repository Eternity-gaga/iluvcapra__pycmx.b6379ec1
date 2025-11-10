# pycmx
# (c) 2023 Jamie Hardt

from .parse_cmx_statements import (
    StmtEvent, StmtClipName, StmtSourceFile, StmtAudioExt, StmtUnrecognized,
    StmtEffectsName)
from .edit import Edit

from typing import List, Generator, Optional, Tuple, Any


class Event:
    """
    Represents a collection of :class:`~pycmx.edit.Edit` s, all with the same
    event number. """

    def __init__(self, statements):
        self._statements = statements

    @property
    def number(self) -> int:
        """
        Return the event number.
        """
        event_stmt = self._edit_statements()[0]
        return event_stmt.event

    @property
    def edits(self) -> List[Edit]:
        """
        Returns the edits. Most events will have a single edit, a single event
        will have multiple edits when a dissolve, wipe or key transition needs
        to be performed.
        """
        edits = []
        for event_stmt, audio_ext in self._statements_with_audio_ext():
            edits.append(Edit(
                event_stmt=event_stmt,
                audio_ext=audio_ext,
                clip_name_stmts=self._clip_name_statements(),
                source_file_stmts=self._source_file_statements(),
                trans_name_stmts=self._trans_name_statements()
            ))
        return edits

    @property
    def unrecognized_statements(self) -> Generator[StmtUnrecognized, None, None]:
        """
        A generator for all the unrecognized statements in the event.
        """
        for stmt in self._statements:
            if isinstance(stmt, StmtUnrecognized):
                yield stmt

    def _trans_name_statements(self) -> List[StmtEffectsName]:
        return [stmt for stmt in self._statements if isinstance(stmt, StmtEffectsName)]

    def _edit_statements(self) -> List[StmtEvent]:
        return [stmt for stmt in self._statements if isinstance(stmt, StmtEvent)]

    def _clip_name_statements(self) -> List[StmtClipName]:
        return [stmt for stmt in self._statements if isinstance(stmt, StmtClipName)]

    def _source_file_statements(self) -> List[StmtSourceFile]:
        return [stmt for stmt in self._statements if isinstance(stmt, StmtSourceFile)]

    def _statements_with_audio_ext(self) -> Generator[Tuple[StmtEvent, Optional[StmtAudioExt]], None, None]:
        audio_exts = [stmt for stmt in self._statements if isinstance(stmt, StmtAudioExt)]
        for event_stmt in self._edit_statements():
            matching_audio_ext = None
            for audio_ext in audio_exts:
                if audio_ext.event == event_stmt.event and audio_ext.track == event_stmt.track:
                    matching_audio_ext = audio_ext
                    break
            yield (event_stmt, matching_audio_ext)
