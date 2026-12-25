from collections import OrderedDict
from typing import Optional


class EvictionPolicy:
    """Interface que toda politica de evicao deve implementar."""

    def on_access(self, key: str) -> None:
        raise NotImplementedError

    def on_insert(self, key: str) -> None:
        raise NotImplementedError

    def on_remove(self, key: str) -> None:
        raise NotImplementedError

    def evict_candidate(self) -> Optional[str]:
        raise NotImplementedError


class LruPolicy(EvictionPolicy):
    """Least Recently Used: descarta a chave que ha mais tempo nao e
    acessada (leitura ou escrita)."""

    def __init__(self):
        self._order: OrderedDict = OrderedDict()

    def on_access(self, key: str) -> None:
        self._order.move_to_end(key)

    def on_insert(self, key: str) -> None:
        self._order[key] = True
        self._order.move_to_end(key)

    def on_remove(self, key: str) -> None:
        self._order.pop(key, None)

    def evict_candidate(self) -> Optional[str]:
        if not self._order:
            return None
        return next(iter(self._order))


class LfuPolicy(EvictionPolicy):
    """Least Frequently Used: descarta a chave com menor numero de acessos;
    em caso de empate, descarta a que foi inserida/acessada ha mais tempo
    entre as empatadas (desempate por LRU dentro da mesma frequencia)."""

    def __init__(self):
        self._frequency: dict = {}
        self._insertion_order: OrderedDict = OrderedDict()

    def on_access(self, key: str) -> None:
        self._frequency[key] = self._frequency.get(key, 0) + 1
        self._insertion_order.move_to_end(key)

    def on_insert(self, key: str) -> None:
        self._frequency[key] = 1
        self._insertion_order[key] = True
        self._insertion_order.move_to_end(key)

    def on_remove(self, key: str) -> None:
        self._frequency.pop(key, None)
        self._insertion_order.pop(key, None)

    def evict_candidate(self) -> Optional[str]:
        if not self._frequency:
            return None
        min_freq = min(self._frequency.values())
        for key in self._insertion_order:
            if self._frequency[key] == min_freq:
                return key
        return None
