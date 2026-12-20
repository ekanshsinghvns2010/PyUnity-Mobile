from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


class StateMachine:
    def __init__(self, initial_state: str = "idle") -> None:
        self.current_state: str = initial_state
        self._on_enter: Dict[str, Callable[[Any], None]] = {}
        self._on_tick: Dict[str, Callable[[Any, float], Optional[str]]] = {}
        self._on_exit: Dict[str, Callable[[Any], None]] = {}

    def add_state(
        self,
        name: str,
        on_tick: Callable[[Any, float], Optional[str]],
        on_enter: Optional[Callable[[Any], None]] = None,
        on_exit: Optional[Callable[[Any], None]] = None,
    ) -> None:
        self._on_tick[name] = on_tick
        if on_enter:
            self._on_enter[name] = on_enter
        if on_exit:
            self._on_exit[name] = on_exit

    def transition(self, target: str, owner: Any) -> None:
        if target == self.current_state:
            return
        exit_fn = self._on_exit.get(self.current_state)
        if exit_fn:
            exit_fn(owner)
        self.current_state = target
        enter_fn = self._on_enter.get(target)
        if enter_fn:
            enter_fn(owner)

    def update(self, owner: Any, dt: float) -> str:
        tick_fn = self._on_tick.get(self.current_state)
        if tick_fn:
            nxt = tick_fn(owner, dt)
            if nxt and nxt != self.current_state:
                self.transition(nxt, owner)
        return self.current_state


class BTNode:
    def tick(self, blackboard: Dict[str, Any]) -> str:
        raise NotImplementedError


@dataclass
class BTAction(BTNode):
    fn: Callable[[Dict[str, Any]], str]

    def tick(self, blackboard: Dict[str, Any]) -> str:
        return self.fn(blackboard)


@dataclass
class BTSequence(BTNode):
    children: List[BTNode] = field(default_factory=list)

    def tick(self, blackboard: Dict[str, Any]) -> str:
        for child in self.children:
            status = child.tick(blackboard)
            if status != "SUCCESS":
                return status
        return "SUCCESS"


@dataclass
class BTSelector(BTNode):
    children: List[BTNode] = field(default_factory=list)

    def tick(self, blackboard: Dict[str, Any]) -> str:
        for child in self.children:
            status = child.tick(blackboard)
            if status == "SUCCESS" or status == "RUNNING":
                return status
        return "FAILURE"
