# Adaptive Cache Eviction

Cache de capacidade fixa com politica de evicao plugavel — LRU (Least
Recently Used) ou LFU (Least Frequently Used) — permitindo escolher a
estrategia mais adequada ao padrao de acesso sem reescrever o cache.

## Funcionalidades

- `AdaptiveCache(capacity, policy)`: cria um cache com capacidade fixa e
  politica `"lru"` ou `"lfu"`.
- `get(chave)` / `put(chave, valor)`: operacoes basicas; `put` retorna a
  chave removida por evicao, se alguma foi necessaria.
- Contadores de `hits`, `misses`, `evictions` e `hit_rate()` para
  observabilidade do comportamento do cache.
- Politicas implementadas como classes independentes (`LruPolicy`,
  `LfuPolicy`) atras de uma interface comum, facilitando adicionar novas
  estrategias (ex: ARC, 2Q) sem alterar `AdaptiveCache`.

## Problema resolvido / Arquitetura

Caches de capacidade limitada precisam decidir o que descartar quando
ficam cheios. LRU assume que o dado acessado mais recentemente tem mais
chance de ser acessado de novo em breve — bom para a maioria das cargas
de trabalho com localidade temporal. LFU assume que o dado acessado mais
vezes no total e mais "importante" — melhor quando alguns itens sao
consistentemente populares, mesmo que nao tenham sido acessados agora
ha pouco (LRU os descartaria erroneamente por estarem "frios"
momentaneamente). Separar a politica de evicao do cache em si (padrao
Strategy) permite trocar de LRU para LFU conforme o padrao de acesso real
observado em producao, sem reescrever a estrutura de dados do cache.

- `src/adaptive_cache/policies.py` — `LruPolicy` (baseada em
  `OrderedDict`) e `LfuPolicy` (contagem de frequencia com desempate por
  ordem de insercao/acesso).
- `src/adaptive_cache/cache.py` — `AdaptiveCache`: delega todas as
  decisoes de ordenacao/evicao a politica escolhida.

## Instalacao

```powershell
pip install -r requirements.txt
```

## Uso

```python
from adaptive_cache.cache import AdaptiveCache

cache = AdaptiveCache(capacity=100, policy="lfu")
cache.put("usuario:1", {"nome": "Lucas"})
usuario = cache.get("usuario:1")
print(cache.hit_rate())
```

## Testes

```powershell
pytest -v
```

12 testes cobrindo evicao correta para ambas as politicas, desempate de
LFU por recencia, atualizacao de ordem de acesso, e as metricas de
hits/misses/evictions/hit_rate.

## Limitacoes conhecidas

- Em memoria, de processo unico; nao e um cache distribuido.
- `LfuPolicy.evict_candidate` percorre a ordem de insercao para achar o
  menor frequencia (O(n) no pior caso); uma implementacao de producao
  usaria uma estrutura de buckets de frequencia para O(1) amortizado.

## Licenca

MIT
