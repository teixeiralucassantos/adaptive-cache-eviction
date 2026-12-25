import pytest

from adaptive_cache.cache import AdaptiveCache, KeyNotFoundError


def test_put_and_get_within_capacity():
    cache = AdaptiveCache(capacity=3, policy="lru")
    cache.put("a", 1)
    assert cache.get("a") == 1


def test_get_missing_key_raises_and_counts_miss():
    cache = AdaptiveCache(capacity=3)
    with pytest.raises(KeyNotFoundError):
        cache.get("inexistente")
    assert cache.misses == 1


def test_invalid_capacity_raises():
    with pytest.raises(ValueError):
        AdaptiveCache(capacity=0)


def test_invalid_policy_raises():
    with pytest.raises(ValueError):
        AdaptiveCache(capacity=3, policy="mru")


def test_lru_evicts_least_recently_used():
    cache = AdaptiveCache(capacity=2, policy="lru")
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")  # "a" agora e o mais recentemente usado
    evicted = cache.put("c", 3)
    assert evicted == "b"
    assert "a" in cache
    assert "b" not in cache


def test_lru_access_order_updates_on_put_of_existing_key():
    cache = AdaptiveCache(capacity=2, policy="lru")
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", "atualizado")  # atualizar "a" tambem conta como acesso
    evicted = cache.put("c", 3)
    assert evicted == "b"


def test_lfu_evicts_least_frequently_used():
    cache = AdaptiveCache(capacity=2, policy="lfu")
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")
    cache.get("a")
    cache.get("b")
    evicted = cache.put("c", 3)
    assert evicted == "b"  # "a" tem 2 acessos extras (+1 insercao), "b" tem 1


def test_lfu_tie_breaks_by_least_recently_used_among_same_frequency():
    cache = AdaptiveCache(capacity=2, policy="lfu")
    cache.put("a", 1)
    cache.put("b", 2)
    # ambos com frequencia 1 (apenas insercao); "a" foi inserido primeiro
    evicted = cache.put("c", 3)
    assert evicted == "a"


def test_hit_rate_calculation():
    cache = AdaptiveCache(capacity=3)
    cache.put("a", 1)
    cache.get("a")
    cache.get("a")
    try:
        cache.get("b")
    except KeyNotFoundError:
        pass
    assert cache.hit_rate() == pytest.approx(2 / 3)


def test_hit_rate_with_no_accesses_is_zero():
    cache = AdaptiveCache(capacity=3)
    assert cache.hit_rate() == 0.0


def test_put_within_capacity_does_not_evict():
    cache = AdaptiveCache(capacity=3, policy="lru")
    cache.put("a", 1)
    evicted = cache.put("b", 2)
    assert evicted is None
    assert len(cache) == 2


def test_evictions_counter_increments_on_each_eviction():
    cache = AdaptiveCache(capacity=1, policy="lru")
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    assert cache.evictions == 2
