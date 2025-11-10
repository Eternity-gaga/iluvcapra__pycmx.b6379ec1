# pycmx
# (c) 2018 Jamie Hardt

from .parse_cmx_statements import (
    StmtUnrecognized, StmtEvent, StmtSourceUMID)
from .event import Event
from .channel_map import ChannelMap

from typing import Generator


class EditList:
    """
    Represents an entire edit decision list as returned by
    :func:`~pycmx.parse_cmx3600()`.
    """

    def __init__(self, statements):
        self._statements = statements

    @property
    def format(self) -> str:
        format_type = "unknown"
        for stmt in self._statements:
            if isinstance(stmt, StmtEvent):
                if stmt.number > 999:
                    return "3600"
                elif stmt.number > 99:
                    return "File128"
                else:
                    return "File32"
        return format_type

    @property
    def channels(self) -> ChannelMap:
        channel_map = ChannelMap()
        for stmt in self._statements:
            if isinstance(stmt, StmtEvent):
                channel_map.update(stmt.channels)
        return channel_map

    @property
    def title(self) -> str:
        for stmt in self._statements:
            if hasattr(stmt, 'title'):
                return stmt.title
        return ""

    @property
    def unrecognized_statements(self) -> Generator[StmtUnrecognized, None, None]:
        for stmt in self._statements:
            if isinstance(stmt, StmtUnrecognized):
                yield stmt

    @property
    def events(self) -> Generator[Event, None, None]:
        for stmt in self._statements:
            if isinstance(stmt, StmtEvent):
                yield Event(stmt)

    @property
    def sources(self) -> Generator[StmtSourceUMID, None, None]:
        for stmt in self._statements:
            if isinstance(stmt, StmtSourceUMID):
                yield stmt
