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
        self.statements = statements

    @property
    def number(self) -> int:
        """
        Return the event number.
        """
        return int(self._edit_statements()[0].event)

    @property
    def edits(self) ->List[Edit]:
        """
        Returns the edits. Most events will have a single edit, a single event
        will have multiple edits when a dissolve, wipe or key transition needs
        to be performed.
        """
        edit_statements = self._edit_statements()
        clip_names = self._clip_name_statements()
        source_files = self._source_file_statements()
        trans_names = self._trans_name_statements()
    
        edits = []
        for edit_stmt in edit_statements:
            # Find matching clip name
            clip_name = next((cn for cn in clip_names if cn.track == edit_stmt.track), None)
            # Find matching source file
            source_file = next((sf for sf in source_files if sf.track == edit_stmt.track), None)
            # Find matching transition name
            trans_name = next((tn for tn in trans_names if tn.track == edit_stmt.track), None)
        
            edits.append(Edit(edit_stmt, clip_name, source_file, trans_name))
    
        return edits

    @property
    def unrecognized_statements(self) -> Generator[StmtUnrecognized, None,
                                                   None]:
        """
        A generator for all the unrecognized statements in the event.
        """
        for s in self.statements:
            if type(s) is StmtUnrecognized:
                yield s

    def _trans_name_statements(self) -> List[StmtEffectsName]:
        return [s for s in self.statements if type(s) is StmtEffectsName]

    def _edit_statements(self) -> List[StmtEvent]:
        return [s for s in self.statements if type(s) is StmtEvent]

    def _clip_name_statements(self) -> List[StmtClipName]:
        return [s for s in self.statements if type(s) is StmtClipName]

    def _source_file_statements(self) -> List[StmtSourceFile]:
        return [s for s in self.statements if type(s) is StmtSourceFile]

    def _statements_with_audio_ext(self) -> Generator[
            Tuple[StmtEvent, Optional[StmtAudioExt]], None, None]:
        for (s1, s2) in zip(self.statements, self.statements[1:]):
            if type(s1) is StmtEvent and type(s2) is StmtAudioExt:
                yield (s1, s2)
            elif type(s1) is StmtEvent:
                yield (s1, None)
