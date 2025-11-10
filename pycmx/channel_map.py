# pycmx
# (c) 2018 Jamie Hardt

from re import (compile, match)
from typing import Dict, Tuple, Generator


class ChannelMap:
    """
    Represents a set of all the channels to which an event applies.
    """
    _chan_map: Dict[str, Tuple] = {'V': (True, False, False), 'A': (False, 
        True, False), 'A2': (False, False, True), 'AA': (False, True, True),
        'B': (True, True, False), 'AA/V': (True, True, True), 'A2/V': (True,
        False, True)}

    def __init__(self, v=False, audio_channels=set()):
        self._video = v
        self._audio_channels = set(audio_channels)

    @property
    def video(self) -> bool:
        """True if video is included"""
        return self._video

    @property
    def audio(self) -> bool:
        """True if an audio channel is included"""
        return len(self._audio_channels) > 0

    @property
    def channels(self) -> Generator[int, None, None]:
        """A generator for each audio channel"""
        for channel in sorted(self._audio_channels):
            yield channel

    @property
    def a1(self) -> bool:
        """True if A1 is included"""
        return 1 in self._audio_channels

    @a1.setter
    def a1(self, val: bool):
        if val:
            self._audio_channels.add(1)
        else:
            self._audio_channels.discard(1)

    @property
    def a2(self) -> bool:
        """True if A2 is included"""
        return 2 in self._audio_channels

    @a2.setter
    def a2(self, val: bool):
        if val:
            self._audio_channels.add(2)
        else:
            self._audio_channels.discard(2)

    @property
    def a3(self) -> bool:
        """True if A3 is included"""
        return 3 in self._audio_channels

    @a3.setter
    def a3(self, val: bool):
        if val:
            self._audio_channels.add(3)
        else:
            self._audio_channels.discard(3)

    @property
    def a4(self) -> bool:
        """True if A4 is included"""
        return 4 in self._audio_channels

    @a4.setter
    def a4(self, val: bool):
        if val:
            self._audio_channels.add(4)
        else:
            self._audio_channels.discard(4)

    def get_audio_channel(self, chan_num) -> bool:
        """True if chan_num is included"""
        return chan_num in self._audio_channels

    def set_audio_channel(self, chan_num, enabled: bool):
        """If enabled is true, chan_num will be included"""
        if enabled:
            self._audio_channels.add(chan_num)
        else:
            self._audio_channels.discard(chan_num)

    def _append_event(self, event_str):
        """Handle appending event string to update channels"""
        if event_str in self._chan_map:
            v, a1, a2 = self._chan_map[event_str]
            self._video = v
            if a1:
                self._audio_channels.add(1)
            if a2:
                self._audio_channels.add(2)

    def _append_ext(self, audio_ext):
        """Handle appending audio extension to update channels"""
        if audio_ext == 'A1':
            self._audio_channels.add(1)
        elif audio_ext == 'A2':
            self._audio_channels.add(2)
        elif audio_ext == 'A3':
            self._audio_channels.add(3)
        elif audio_ext == 'A4':
            self._audio_channels.add(4)

    def __or__(self, other):
        """
        the logical union of this channel map with another
        """
        new_video = self.video or other.video
        new_audio = self._audio_channels.union(other._audio_channels)
        return ChannelMap(v=new_video, audio_channels=new_audio)
