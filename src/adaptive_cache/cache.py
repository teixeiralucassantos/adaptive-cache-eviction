from typing import Any, Dict, Optional

from .policies import EvictionPolicy, LruPolicy, LfuPolicy


class KeyNotFoundError(Exception):
    pass


class AdaptiveCache:
    """Cache com capacidade fixa e politica de evicao plugavel (LRU ou
    LFU), permitindo escolher a estrategia mais adequada ao padrao de
    acesso sem reescrever o cache em si -- o mesmo principio de design por
    tras do `maxsize`/`typed` do `functools.lru_cache`, mas com LFU como
    alternativa e com introspeccao de hits/misses."""

    _POLICIES = {"lru": LruPolicy, "lfu": LfuPolicy}

    def __init__(self, capacity: int, policy: str = "lru"):
        if capacity <= 0:
            raise ValueError("capacity deve ser positiva")
        if policy not in self._POLICIES:
            raise ValueError(f"politica desconhecida: '{policy}'")
        self._capacity = capacity
        self._policy: EvictionPolicy = self._POLICIES[policy]()
        self._data: Dict[str, Any] = {}
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    def get(self, key: str) -> Any:
        if key not in self._data:
            self._misses += 1
            raise KeyNotFoundError(f"chave '{key}' nao encontrada no cache")
        self._hits += 1
        self._policy.on_access(key)
        return self._data[key]

    def put(self, key: str, value: Any) -> Optional[str]:
        """Insere/atualiza uma chave. Retorna a chave removida por evicao,
        se alguma evicao foi necessaria para abrir espaco, ou None."""
        evicted_key = None
        if key in self._data:
            self._data[key] = value
            self._policy.on_access(key)
            return None

        if len(self._data) >= self._capacity:
            evicted_key = self._policy.evict_candidate()
            if evicted_key is not None:
                del self._data[evicted_key]
                self._policy.on_remove(evicted_key)
                self._evictions += 1

        self._data[key] = value
        self._policy.on_insert(key)
        return evicted_key

    def __contains__(self, key: str) -> bool:
        return key in self._data

    def __len__(self) -> int:
        return len(self._data)

    @property
    def hits(self) -> int:
        return self._hits

    @property
    def misses(self) -> int:
        return self._misses

    @property
    def evictions(self) -> int:
        return self._evictions

    def hit_rate(self) -> float:
        total = self._hits + self._misses
        if total == 0:
            return 0.0
        return self._hits / total
