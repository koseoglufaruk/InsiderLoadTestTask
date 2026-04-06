# n11.com Search Module - Load Test Framework

Enterprise-level, **data-driven** load test framework for the n11.com search module. Built on Locust with a clean, SOLID architecture: scenarios are defined in YAML, validation is composable, and the HTTP client is generic.

## Hizli Baslangic

```bash
cd n11-load-test
pip install -r requirements.txt

# Web UI (http://localhost:8089)
python -m locust -H https://www.n11.com

# Headless / CI
python -m locust --headless -u 1 -r 1 --run-time 30s -H https://www.n11.com
```

## Mimari Genel Bakis

```
config/scenarios.yaml      <- Hangi senaryolar calisacak
config/test_data.yaml      <- Hangi data kullanilacak
config/settings.py         <- Env-based runtime ayarlari (timeout, threshold, ...)
config/loader.py           <- Generic YAML reader

core/
  http_client.py           <- Generic HTTP (cloudscraper + Locust event bridge)
  request_builder.py       <- Fluent search URL builder
  response.py              <- Library-agnostic HttpResponse value object

validation/
  base.py                  <- ValidationRule ABC + ValidationResult
  rules.py                 <- StatusCodeRule, MinSizeRule, ContentContainsAnyRule, ...
  chain.py                 <- ValidationChain (composable strategy executor)
  profiles.py              <- Named profiles (has_results, no_results, smoke)

scenarios/
  base.py                  <- Scenario ABC
  specs.py                 <- SearchSpec / JourneySpec immutable value objects
  test_data_repository.py  <- YAML-backed test data access
  search_scenario.py       <- Tek generic SearchScenario
  journey_scenario.py      <- Multi-step JourneyScenario
  factory.py               <- ScenarioFactory (type -> scenario class)
  registry.py              <- ScenarioRegistry (weighted picker)

locustfile.py              <- ~50 satir, sadece wiring
```

### Kontrol Akisi

```
locustfile.py
   |
   v
ScenarioRegistry.from_yaml(scenarios.yaml, test_data.yaml, HttpClient)
   |
   +--> YamlConfigLoader.load(...)              (config IO)
   +--> TestDataRepository(...)                 (random pool access)
   +--> ScenarioFactory.create(type, ...)
            |
            +--> SearchScenario(spec, client, repo)  ya da
            +--> JourneyScenario(spec, client, repo)

Locust her tick'te:
   user.run_scenario()
       -> registry.pick()              (weighted random)
       -> scenario.execute()
            -> SearchRequestBuilder.build()
            -> HttpClient.get(url, name)         (Cloudflare + Locust event)
            -> ValidationProfileFactory.create("has_results").validate(response)
```

## SOLID Uygulamasi

| Prensip | Uygulanis |
|---------|-----------|
| **S** - Single Responsibility | Her modul tek bir is yapar: `HttpClient` HTTP, `SearchRequestBuilder` URL, `ValidationChain` dogrulama, `ScenarioRegistry` secim, `TestDataRepository` data erisimi. |
| **O** - Open/Closed | Yeni senaryo: YAML'a satir ekle. Yeni validation rule: `validation/rules.py`'a class ekle. Yeni scenario type: `ScenarioFactory.register_type()`. Mevcut hicbir dosya degismez. |
| **L** - Liskov Substitution | `Scenario`'dan turetilen her sinif (`SearchScenario`, `JourneyScenario`) `ScenarioRegistry` icinde birbirinin yerine kullanilabilir. `ValidationRule`'dan turetilen her rule `ValidationChain` icinde calisir. |
| **I** - Interface Segregation | `Scenario` sadece `name` + `execute()`. `ValidationRule` sadece `check()`. Hicbir client gereksiz method'a bagimli degil. |
| **D** - Dependency Inversion | `SearchScenario` -> `HttpClient` (abstraction), `ValidationChain` (abstraction); concrete cloudscraper'a bagimli degil. `locustfile.py` -> `ScenarioRegistry` (abstraction), YAML pathleri config'den. |

## Tasarim Pattern'leri

- **Strategy** - `ValidationRule` aile sinifi, `ValidationChain` icinde calisirilir
- **Composite** - `ValidationChain` birden fazla `ValidationRule`'u tek bir validate cagrisinda toplar; `JourneyScenario` birden fazla `SearchScenario` adimi yonetir
- **Factory** - `ScenarioFactory`, `ValidationProfileFactory`
- **Registry** - `ScenarioRegistry`, weighted random picker
- **Builder** - `SearchRequestBuilder` (fluent API)
- **Repository** - `TestDataRepository` (data source abstraction)
- **Value Object** - `HttpResponse`, `SearchSpec`, `JourneySpec`, `ValidationResult`

## YAML ile Senaryo Tanimlama

`config/scenarios.yaml`:

```yaml
scenarios:
  - name: S1_basic_search
    type: search
    weight: 3
    spec:
      term_pool: popular
      validate: has_results

  - name: S5_sorted_search
    type: search
    weight: 2
    spec:
      term_pool: popular
      sort_pool: all
      validate: has_results

  - name: S8_user_journey
    type: journey
    weight: 2
    spec:
      steps:
        - action: homepage
        - action: search
          term_pool: popular
          validate: has_results
        - action: search
          term_pool: popular
          sort_pool: all
          page_range: [2, 5]
          validate: has_results
```

### Search Spec Alanlari

| Alan | Tip | Aciklama |
|------|-----|----------|
| `term_pool` | string (zorunlu) | `test_data.yaml > term_pools` icindeki anahtar |
| `sort_pool` | string | `test_data.yaml > sort_pools` (rastgele bir tanesi secilir) |
| `filter_pool` | string | `test_data.yaml > filter_pools` (rastgele) |
| `page_range` | `[min, max]` | Inclusive range, rastgele sayfa secilir |
| `validate` | string | `has_results` \| `no_results` \| `smoke` |

### Journey Spec

`steps:` listesi, her step `action: homepage` veya `action: search` (search step'i tum SearchSpec alanlarini destekler).

## Test Datasi Tanimlama

`config/test_data.yaml`:

```yaml
term_pools:
  popular:
    - laptop
    - telefon
    - kulaklık
  turkish_chars:
    - çep telefonu
    - büyük çanta
  no_result:
    - xyzabc123nonsense

sort_pools:
  all: [PRICE_LOW, PRICE_HIGH, SALES_VOLUME, REVIEWS, NEWEST]
  price: [PRICE_LOW, PRICE_HIGH]

filter_pools:
  processor:
    - Intel Core i7
    - Intel Core i5
```

**Yeni terim eklemek = YAML'a satir eklemek. Kod degisikligi yok.**

## Yeni Ozellikler Ekleme

### Yeni Senaryo Eklemek

`config/scenarios.yaml`'a satir ekle. Bu kadar.

```yaml
- name: my_new_scenario
  type: search
  weight: 5
  spec:
    term_pool: multi_word
    sort_pool: price
    validate: has_results
```

### Yeni Validation Rule Eklemek

`validation/rules.py`'a yeni `ValidationRule` subclass ekle:

```python
class HasMinProductCountRule(ValidationRule):
    def __init__(self, min_count: int) -> None:
        self._min = min_count

    def check(self, response: HttpResponse) -> RuleResult:
        count = response.body.count('class="product-item"')
        if count >= self._min:
            return RuleResult.ok(self.name)
        return RuleResult.fail(self.name, f"only {count} products")
```

Sonra `validation/profiles.py`'a yeni profile ekle veya mevcut bir profile chain'ine dahil et.

### Yeni Scenario Type Eklemek

```python
# my_module.py
from scenarios.factory import ScenarioFactory

def my_builder(name, spec, client, data):
    return MyCustomScenario(...)

ScenarioFactory.register_type("my_type", my_builder)
```

Sonra `scenarios.yaml`'da `type: my_type` kullan.

## Ortam Degiskenleri

| Degisken | Varsayilan | Aciklama |
|----------|-----------|----------|
| `N11_BASE_URL` | `https://www.n11.com` | Hedef host |
| `N11_SEARCH_PATH` | `/arama` | Arama endpoint path |
| `N11_TIMEOUT` | `30` | HTTP timeout (saniye) |
| `N11_MAX_RESPONSE_TIME` | `5000` | Soft response time threshold (ms) |
| `N11_MIN_RESPONSE_SIZE` | `1000` | Minimum response body boyutu (byte) |
| `N11_EXPECTED_STATUS` | `200` | Beklenen status code |
| `N11_WAIT_MIN` / `N11_WAIT_MAX` | `1` / `3` | Istekler arasi rastgele bekleme (saniye) |
| `N11_TEST_DATA` | `config/test_data.yaml` | Test data YAML path |
| `N11_SCENARIOS` | `config/scenarios.yaml` | Scenario YAML path |

Ornek:

```bash
N11_SCENARIOS=config/scenarios_smoke.yaml \
N11_MAX_RESPONSE_TIME=3000 \
python -m locust --headless -u 1 -r 1 --run-time 30s -H https://www.n11.com
```

## Calistirma Modlari

```bash
# 1) Web UI
python -m locust -H https://www.n11.com

# 2) Headless
python -m locust --headless -u 1 -r 1 --run-time 30s -H https://www.n11.com

# 3) HTML rapor
python -m locust --headless -u 1 -r 1 --run-time 1m -H https://www.n11.com --html=report.html

# 4) CSV (CI/CD icin)
python -m locust --headless -u 1 -r 1 --run-time 1m -H https://www.n11.com --csv=results/n11

# 5) Farkli scenario seti
N11_SCENARIOS=config/scenarios_smoke.yaml python -m locust ...
```

## Test Senaryolari (Default Set)

Asagidaki 8 senaryo `config/scenarios.yaml` icinde tanimli olarak gelir. Her biri arama modulunun farkli bir davranisini stres altinda dogrular.

### Ozet Tablo

| ID | Senaryo | Type | Weight | Validation |
|----|---------|------|--------|------------|
| S1 | Basit Arama | search | 3 | has_results |
| S2 | Sonucsuz Arama | search | 1 | no_results |
| S3 | Turkce Karakter | search | 2 | has_results |
| S4 | Sayfalama | search | 2 | has_results |
| S5 | Siralama | search | 2 | has_results |
| S6 | Filtre | search | 2 | has_results |
| S7 | Kombine | search | 1 | has_results |
| S8 | Kullanici Akisi | journey | 2 | smoke + has_results |

---

### S1 - Basit Arama (Basic Search)

**Amac:** Arama modulunun temel performansini olcmek; populer terimlerle yapilan en yaygin arama davranisini simule etmek.

- **Given:** Kullanici siteye girer
- **When:** `popular` havuzundan rastgele bir terim ile arama yapar (`laptop`, `telefon`, `kulaklık`, `tablet`, `monitor`)
- **Then:** HTTP 200 + body icinde urun listesi (`product-item` marker'i) bulunmali
- **URL:** `GET /arama?q=laptop`
- **Weight:** 3 (en sik calisan senaryo, gercek trafigi temsil eder)

---

### S2 - Sonucsuz Arama (Empty Search)

**Amac:** Arama altsisteminin hicbir sonuc donmedigi durumda nasil davrandigini olcmek; "no result" sayfasinin SSR maliyetini gormek.

- **Given:** Kullanici siteye girer
- **When:** Anlamsiz bir terim ile arama yapar (`xyzabc123nonsense`, `qwerty98765invalid`)
- **Then:** HTTP 200 + body icinde "0 ürün" veya benzeri bos sonuc marker'i bulunmali
- **URL:** `GET /arama?q=xyzabc123nonsense`
- **Weight:** 1 (edge case, dusuk frekansli)

---

### S3 - Turkce Karakter Arama (Turkish Char Search)

**Amac:** Cogul karakter encoding davranisini dogrulamak; Turkce karakterlerin (c, s, g, u, o, i) URL encoding ile arama altsistemine dogru iletildigini test etmek.

- **Given:** Kullanici siteye girer
- **When:** Turkce karakter iceren bir terim ile arama yapar (`çep telefonu`, `büyük çanta`, `gömlek`, `şarj aleti`)
- **Then:** HTTP 200 + body icinde urun listesi bulunmali (encoding bozulmamis olmali)
- **URL:** `GET /arama?q=%C3%A7ep+telefonu`
- **Weight:** 2

---

### S4 - Sayfalama (Pagination Search)

**Amac:** Pagination performansini olcmek; ilk sayfa disindaki sayfa cagrilarinin (cache miss potansiyeli) maliyetini gormek.

- **Given:** Kullanici siteye girer ve bir arama yapmis
- **When:** 2-5 araligindan rastgele bir sayfaya gecis yapar (`pg=2`..`pg=5`)
- **Then:** HTTP 200 + body icinde urun listesi bulunmali
- **URL:** `GET /arama?q=laptop&pg=3`
- **Weight:** 2

---

### S5 - Siralama (Sorted Search)

**Amac:** Farkli sort algoritmalarinin (PRICE_LOW, PRICE_HIGH, SALES_VOLUME, REVIEWS, NEWEST) backend uzerindeki performans etkisini olcmek.

- **Given:** Kullanici siteye girer
- **When:** Bir arama terimi ile birlikte rastgele bir siralama secer (`srt=PRICE_LOW`, `srt=NEWEST`, ...)
- **Then:** HTTP 200 + body icinde siralanmis urun listesi bulunmali
- **URL:** `GET /arama?q=laptop&srt=PRICE_LOW`
- **Weight:** 2

---

### S6 - Filtreli Arama (Filtered Search)

**Amac:** Faceted search performansini olcmek; filtre uygulandiginda backend'in dogru sonucu nasil hizla getirdigini test etmek.

- **Given:** Kullanici siteye girer
- **When:** Bir arama terimi ile birlikte islemci filtresi uygular (`Intel Core i7`, `Intel Core i5`, `Amd Ryzen 7`, `Intel Core i9`)
- **Then:** HTTP 200 + body icinde filtrelenmis urun listesi bulunmali
- **URL:** `GET /arama?q=laptop&nbt=Intel%20Core%20i7`
- **Weight:** 2

---

### S7 - Kombine Arama (Combined Search)

**Amac:** En agir arama senaryosu - tum parametreler ayni anda. Backend'in karmasik query'lere nasil cevap verdigini olcmek.

- **Given:** Kullanici siteye girer
- **When:** Bir terim ile arama + siralama + sayfalama + filtre ayni anda uygular
- **Then:** HTTP 200 + body icinde urun listesi bulunmali
- **URL:** `GET /arama?q=laptop&srt=PRICE_LOW&pg=2&nbt=Intel%20Core%20i7`
- **Weight:** 1 (en az frekans, en agir yuk)

---

### S8 - Tam Kullanici Akisi (User Journey)

**Amac:** Gercek bir kullanicinin uctan uca davranisini simule etmek; sirali isteklerin toplam latency'sini olcmek.

- **Given:** Kullanici siteye yeni girmis
- **When:** Asagidaki adimlari sirayla yapar:
  1. Anasayfayi yukler (`GET /`)
  2. Bir terim ile arama yapar (`GET /arama?q=laptop`)
  3. Sonuclari siralar (`GET /arama?q=laptop&srt=NEWEST`)
  4. Sonraki bir sayfaya gecer (`GET /arama?q=laptop&srt=NEWEST&pg=3`)
- **Then:** Her adimda HTTP 200 dogrulamasi (homepage smoke, arama adimlari has_results)
- **Weight:** 2

---

### Senaryo - Test Tipi Eslestirmesi

| Test Tipi | Ilgili Senaryolar |
|-----------|-------------------|
| Functional smoke | S1, S8 |
| Edge case (empty result) | S2 |
| Encoding / i18n | S3 |
| Pagination performance | S4, S8 |
| Sort performance | S5, S7, S8 |
| Faceted filter performance | S6, S7 |
| End-to-end user journey | S8 |
| Worst-case (all params) | S7 |

## Dogrulanmis URL Pattern

```
GET /arama?q={term}                                       # Basit
GET /arama?q={term}&pg={page}                              # Sayfalama
GET /arama?q={term}&srt={sort}                             # Siralama
GET /arama?q={term}&nbt={filter}                           # Filtre
GET /arama?q={term}&srt=PRICE_LOW&pg=2&nbt=Intel Core i7   # Kombine
```

**Sort Parametreleri:**

| Etiket | Param |
|--------|-------|
| Akilli Siralama | *(default - param yok)* |
| Artan Fiyat | `PRICE_LOW` |
| Azalan Fiyat | `PRICE_HIGH` |
| Cok Satanlar | `SALES_VOLUME` |
| Cok Yorum Alan | `REVIEWS` |
| En Yeniler | `NEWEST` |

## Cloudflare Notu

n11.com Cloudflare WAF arkasinda calisir, dogrudan HTTP istekleri 403 doner. Framework `cloudscraper` kullanarak Cloudflare challenge'larini otomatik cozer. Production'da daha stabil sonuclar icin test IP'sini Cloudflare'da whitelist'e alin veya origin URL'i `N11_BASE_URL` ile gecin.

## Ornek Cikti

```
Type   Name                                                       # reqs   # fails    Avg     Min     Max    Med
GET    [S1_basic_search] q=tablet                                      1   0(0.00%)    34      34      34     34
GET    [S3_turkish_search] q=gömlek                                    1   0(0.00%)  1134    1134    1134   1134
GET    [S4_pagination_search] q=kulaklık | pg=4                        1   0(0.00%)  1093    1093    1093   1093
GET    [S5_sorted_search] q=kulaklık | srt=REVIEWS                     1   0(0.00%)   976     976     976    976
GET    [S6_filtered_search] q=telefon | nbt=Intel Core i9              2   0(0.00%)   960      27    1893     27
GET    [S8_user_journey#1] Homepage                                    1   0(0.00%)   936     936     936    936
GET    [S8_user_journey#2] q=tablet                                    1   0(0.00%)   904     904     904    904
GET    [S8_user_journey#3] q=kulaklık | srt=SALES_VOLUME               1   0(0.00%)  1513    1513    1513   1513
GET    [S8_user_journey#4] q=laptop | srt=PRICE_HIGH | pg=5            1   0(0.00%)  1307    1307    1307   1307
       Aggregated                                                     10   0(0.00%)   982      27    1893    980
```
