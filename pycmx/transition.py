# pycmx
# (c) 2023 Jamie Hardt

from typing import Optional


class Transition:
    """
    A CMX transition: a wipe, dissolve or cut.
    """
    Cut = 'C'
    Dissolve = 'D'
    Wipe = 'W'
    KeyBackground = 'KB'
    Key = 'K'
    KeyOut = 'KO'

    def __init__(self, transition, operand, name=None):
        self._transition = transition
        self._operand = operand
        self._name = name

    @property
    def kind(self) -> Optional[str]:
        return self._transition

    @property
    def cut(self) -> bool:
        return self._transition == self.Cut

    @property
    def dissolve(self) -> bool:
        return self._transition == self.Dissolve

    @property
    def wipe(self) -> bool:
        return self._transition == self.Wipe

    @property
    def effect_duration(self) -> int:
        if self._operand is None:
            return 0
        try:
            return int(self._operand)
        except (ValueError, TypeError):
            return 0

    @property
    def wipe_number(self) -> Optional[int]:
        if not self.wipe or self._operand is None:
            return None
        try:
            return int(self._operand)
        except (ValueError, TypeError):
            return None

    @property
    def key_background(self) -> bool:
        return self._transition == self.KeyBackground

    @property
    def key_foreground(self) -> bool:
        return self._transition == self.Key

    @property
    def key_out(self) -> bool:
        return self._transition == self.KeyOut
