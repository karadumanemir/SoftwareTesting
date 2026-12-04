# Test İnceleme Rehberi (En Sade Haliyle Tüm Testler)

Bu dosya, `tests/test_pricing.py` ve `tests/test_orders.py` dosyalarındaki **75 test senaryosunun tamamını**, `tests/test_starter.py` dosyasındaki en yalın stilde okuyup anlayabilmeniz için hazırlanmıştır. `@pytest.mark.parametrize`, `ids` veya `@pytest.fixture` gibi pytest kısayolları kullanılmamış; her senaryo tek başına çalışan düz bir `def test_...():` fonksiyonu olarak yazılmıştır.

> **Hata Beklenen Testlerde `try / except` Mantığı Nasıl Okunur?**
> Bir çağrının `ValueError` (veya `KeyError`) fırlatması gerekiyorsa, çağrıyı `try:` bloğuna yazarız. Eğer fonksiyon hata fırlatmadan bir sonraki satıra geçerse `assert False` satırı çalışır ve test başarısız olur; beklenen hata fırlatılırsa `except ValueError: pass` (veya `except KeyError: pass`) bloğuna düşer ve test o adımı başarıyla geçer.

---

## BÖLÜM 1: Fiyatlandırma Testleri (`tests/test_pricing.py` — 52 Senaryo)

```python
from bookstore.pricing import discount_rate, shipping_fee, order_total
```

### 1.1 Negatif Ara Toplam ve Sıfır Sınırı (`REQ-P1` — EP & BVA)

**Açıklama (EP & BVA):** Eşdeğerlik Bölümleme (EP) ile geçersiz negatif bölge (`-100`, `-500`, `-10000`, `-15000`), Sınır Değer Analizi (BVA) ile de tam sınır noktaları (`-1` ve `0`) test edilir. Negatif tutarlarda `ValueError` fırlatılmalı, `0` ise geçerli kabul edilmelidir.

```python
def test_discount_rate_negative_bva_minus_1():
    try:
        discount_rate(-1, False, False)
        assert False  # Hata fırlatmalıydı, fırlatmadıysa test kalır
    except ValueError:
        pass


def test_discount_rate_negative_ep_minus_100():
    try:
        discount_rate(-100, False, False)
        assert False
    except ValueError:
        pass


def test_discount_rate_negative_ep_minus_10000():
    try:
        discount_rate(-10000, False, False)
        assert False
    except ValueError:
        pass


def test_shipping_fee_negative_bva_minus_1():
    try:
        shipping_fee(-1, False, False)
        assert False
    except ValueError:
        pass


def test_shipping_fee_negative_ep_minus_100():
    try:
        shipping_fee(-100, False, False)
        assert False
    except ValueError:
        pass


def test_shipping_fee_negative_ep_minus_15000():
    try:
        shipping_fee(-15000, False, False)
        assert False
    except ValueError:
        pass


def test_order_total_negative_bva_minus_1():
    try:
        order_total(-1, False, False, False)
        assert False
    except ValueError:
        pass


def test_order_total_negative_ep_minus_500():
    try:
        order_total(-500, False, False, False)
        assert False
    except ValueError:
        pass


def test_zero_subtotal_is_valid_across_pricing_functions():
    assert discount_rate(0, False, False) == 0
    assert discount_rate(0, True, False) == 10
    assert shipping_fee(0, False, False) == 1000
    assert shipping_fee(0, True, False) == 500
    assert order_total(0, False, False, False) == 1000
    assert order_total(0, True, True, True) == 500
```

---

### 1.2 İndirim Karar Tablosu (`REQ-P2` — Karar Tablosu, 8 Kural)

**Açıklama (Karar Tablosu):** `subtotal >= 10000`, `premium` ve `coupon` koşullarının $2^3 = 8$ farklı kombinasyonunun tamamı ayrı ayrı denenir. Özellikle premium ile kuponun birleşmediği (stack olmadığı) bu kurallarla doğrulanır.

```python
# R1: >= 10000, premium=True, coupon=True -> 15% (kupon eklenmez)
def test_discount_dt_r1_ge10k_premium_coupon():
    assert discount_rate(12000, True, True) == 15


# R2: >= 10000, premium=True, coupon=False -> 15%
def test_discount_dt_r2_ge10k_premium_no_coupon():
    assert discount_rate(12000, True, False) == 15


# R3: < 10000, premium=True, coupon=True -> 10% (kupon eklenmez)
def test_discount_dt_r3_lt10k_premium_coupon():
    assert discount_rate(5000, True, True) == 10


# R4: < 10000, premium=True, coupon=False -> 10%
def test_discount_dt_r4_lt10k_premium_no_coupon():
    assert discount_rate(5000, True, False) == 10


# R5: >= 10000, premium=False, coupon=True -> 5%
def test_discount_dt_r5_ge10k_nonpremium_coupon():
    assert discount_rate(12000, False, True) == 5


# R6: >= 10000, premium=False, coupon=False -> 0%
def test_discount_dt_r6_ge10k_nonpremium_no_coupon():
    assert discount_rate(12000, False, False) == 0


# R7: < 10000, premium=False, coupon=True -> 5%
def test_discount_dt_r7_lt10k_nonpremium_coupon():
    assert discount_rate(5000, False, True) == 5


# R8: < 10000, premium=False, coupon=False -> 0%
def test_discount_dt_r8_lt10k_nonpremium_no_coupon():
    assert discount_rate(5000, False, False) == 0
```

---

### 1.3 İndirim Eşiği Sınır Değerleri (`REQ-P2` — BVA)

**Açıklama (BVA):** Premium indirim oranının `%10`'dan `%15`'e geçtiği `10000` cent eşiği etrafındaki tam sınırlar (`0`, `1`, `9999`, `10000`, `10001`) kontrol edilir. Başlangıç kodundaki `DEF-1` hatası (`subtotal > 10000` yerine `>=` olması gerekir) tam `10000` testinde yakalanmıştır.

```python
def test_discount_bva_0():
    assert discount_rate(0, True, False) == 10
    assert discount_rate(0, True, True) == 10


def test_discount_bva_1():
    assert discount_rate(1, True, False) == 10
    assert discount_rate(1, True, True) == 10


def test_discount_bva_9999():
    assert discount_rate(9999, True, False) == 10
    assert discount_rate(9999, True, True) == 10


def test_discount_bva_10000():
    assert discount_rate(10000, True, False) == 15
    assert discount_rate(10000, True, True) == 15


def test_discount_bva_10001():
    assert discount_rate(10001, True, False) == 15
    assert discount_rate(10001, True, True) == 15
```

---

### 1.4 Kargo Ücreti Karar Tablosu (`REQ-P3` — Karar Tablosu, 8 Kural)

**Açıklama (Karar Tablosu):** `subtotal >= 15000`, `premium` ve `express` koşullarının 8 kombinasyonu tek tek test edilir. `15000` ve üzerinde her koşulda kargo `0`, altında ise premium müşteride `express` ne olursa olsun `500` olmalıdır.

```python
# R1: >= 15000, premium=True, express=True -> 0
def test_shipping_dt_r1_ge15k_premium_express():
    assert shipping_fee(20000, True, True) == 0


# R2: >= 15000, premium=True, express=False -> 0
def test_shipping_dt_r2_ge15k_premium_standard():
    assert shipping_fee(20000, True, False) == 0


# R3: >= 15000, premium=False, express=True -> 0
def test_shipping_dt_r3_ge15k_nonpremium_express():
    assert shipping_fee(20000, False, True) == 0


# R4: >= 15000, premium=False, express=False -> 0
def test_shipping_dt_r4_ge15k_nonpremium_standard():
    assert shipping_fee(20000, False, False) == 0


# R5: < 15000, premium=True, express=True -> 500
def test_shipping_dt_r5_lt15k_premium_express():
    assert shipping_fee(8000, True, True) == 500


# R6: < 15000, premium=True, express=False -> 500
def test_shipping_dt_r6_lt15k_premium_standard():
    assert shipping_fee(8000, True, False) == 500


# R7: < 15000, premium=False, express=True -> 1500
def test_shipping_dt_r7_lt15k_nonpremium_express():
    assert shipping_fee(8000, False, True) == 1500


# R8: < 15000, premium=False, express=False -> 1000
def test_shipping_dt_r8_lt15k_nonpremium_standard():
    assert shipping_fee(8000, False, False) == 1000
```

---

### 1.5 Ücretsiz Kargo Eşiği Sınır Değerleri (`REQ-P3` — BVA)

**Açıklama (BVA):** Ücretsiz kargonun başladığı `15000` cent sınırının hemen altı (`0`, `1`, `14999`), tam üstü (`15000`) ve bir fazlası (`15001`) farklı kargo/üyelik seçenekleriyle doğrulanır.

```python
def test_shipping_bva_0_standard():
    assert shipping_fee(0, False, False) == 1000


def test_shipping_bva_1_express():
    assert shipping_fee(1, False, True) == 1500


def test_shipping_bva_14999_standard():
    assert shipping_fee(14999, False, False) == 1000


def test_shipping_bva_14999_express():
    assert shipping_fee(14999, False, True) == 1500


def test_shipping_bva_14999_premium_standard():
    assert shipping_fee(14999, True, False) == 500


def test_shipping_bva_14999_premium_express():
    assert shipping_fee(14999, True, True) == 500


def test_shipping_bva_15000_standard():
    assert shipping_fee(15000, False, False) == 0


def test_shipping_bva_15000_express():
    assert shipping_fee(15000, False, True) == 0


def test_shipping_bva_15000_premium_standard():
    assert shipping_fee(15000, True, False) == 0


def test_shipping_bva_15000_premium_express():
    assert shipping_fee(15000, True, True) == 0


def test_shipping_bva_15001_express():
    assert shipping_fee(15001, False, True) == 0
```

---

### 1.6 Sipariş Toplamı: Aşağı Yuvarlama (`REQ-P4` — EP & BVA)

**Açıklama (EP & BVA):** İndirim tutarının tam cent'e **aşağı yuvarlandığı** (floor, örneğin `999.9 → 999`, `1500.75 → 1500`, `9.95 → 9`) özellikle ondalık kısmı `.5`'ten büyük sayılar seçilerek test edilir; böylece yanlışlıkla `round()` kullanılırsa hemen yakalanır.

```python
def test_order_total_floor_9999_10pct():
    # 9999 * 10% = 999.9 -> asagi yuvarlama 999; kargo = 500
    assert order_total(9999, True, False, False) == 9999 - 999 + 500


def test_order_total_floor_10005_15pct():
    # 10005 * 15% = 1500.75 -> asagi yuvarlama 1500; kargo = 500
    assert order_total(10005, True, False, False) == 10005 - 1500 + 500


def test_order_total_floor_199_5pct():
    # 199 * 5% = 9.95 -> asagi yuvarlama 9; kargo = 1000
    assert order_total(199, False, True, False) == 199 - 9 + 1000


def test_order_total_floor_1_10pct():
    # 1 * 10% = 0.1 -> asagi yuvarlama 0; kargo = 500
    assert order_total(1, True, False, False) == 1 - 0 + 500


def test_order_total_floor_14999_15pct():
    # 14999 * 15% = 2249.85 -> asagi yuvarlama 2249; kargo = 500
    assert order_total(14999, True, True, True) == 14999 - 2249 + 500
```

---

### 1.7 Sipariş Toplamı: İndirim Öncesi Ara Toplama Göre Kargo ve Sınırlar (`REQ-P4` — BVA & Karar Tablosu)

**Açıklama (BVA & Karar Tablosu):** İndirim uygulandıktan sonra tutar `15000`'in altına düşse bile, ücretsiz kargo kontrolünün **orijinal (indirim öncesi)** ara toplam üzerinden yapıldığı ve `10000`, `10001`, `15000`, `15001` sınırlarında doğru toplam üretildiği test edilir.

```python
def test_order_total_pre_discount_shipping_15000_premium():
    # Orijinal 15000 >= 15000 -> kargo 0 (indirimli tutar 12750 olsa da!)
    assert order_total(15000, True, False, False) == 15000 - 2250 + 0


def test_order_total_pre_discount_shipping_15000_nonpremium_coupon_express():
    # Orijinal 15000 >= 15000 -> kargo 0 (indirimli tutar 14250 olsa da!)
    assert order_total(15000, False, True, True) == 15000 - 750 + 0


def test_order_total_pre_discount_shipping_16000_premium():
    # Orijinal 16000 >= 15000 -> kargo 0 (indirimli tutar 13600 olsa da!)
    assert order_total(16000, True, True, True) == 16000 - 2400 + 0


def test_order_total_bva_10000_premium():
    # 10000 * 15% = 1500 indirim, premium kargo 500 -> toplam 9000
    assert order_total(10000, True, False, False) == 10000 - 1500 + 500


def test_order_total_bva_10001_premium():
    # 10001 * 15% = 1500.15 -> 1500 indirim, premium kargo 500
    assert order_total(10001, True, False, False) == 10001 - 1500 + 500


def test_order_total_bva_15001_nonpremium_express():
    # 0% indirim, 15001 >= 15000 -> kargo 0
    assert order_total(15001, False, False, True) == 15001
```

---

## BÖLÜM 2: Stok ve Sipariş Yaşam Döngüsü Testleri (`tests/test_orders.py` — 23 Senaryo)

```python
from bookstore.orders import Bookstore
```

### 2.1 Geçersiz Sipariş Doğrulaması ve Durumun Bozulmaması (`REQ-O1` — EP & BVA)

**Açıklama (EP & BVA):** Negatif/sıfır adet (`-1`, `0`), negatif/sıfır birim fiyat (`-1`, `0`), bilinmeyen ürün kodu (SKU), stoğu `0` olan ürün ve stoktan fazla adet (`stock + 1`) durumlarında `ValueError` fırlatıldığı ve stok ile sipariş sözlüğünün hiç değişmediği doğrulanır.

```python
def test_place_invalid_quantity_minus_1():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    try:
        shop.place("O-INV-QTY", "BOOK-A", -1, 1000)
        assert False
    except ValueError:
        pass
    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_invalid_quantity_0():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    try:
        shop.place("O-INV-QTY", "BOOK-A", 0, 1000)
        assert False
    except ValueError:
        pass
    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_invalid_unit_price_minus_1():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    try:
        shop.place("O-INV-PRICE", "BOOK-A", 1, -1)
        assert False
    except ValueError:
        pass
    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_invalid_unit_price_0():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    try:
        shop.place("O-INV-PRICE", "BOOK-A", 1, 0)
        assert False
    except ValueError:
        pass
    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_unknown_sku():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    try:
        shop.place("O-UNK-SKU", "NO-SUCH-SKU", 1, 1000)
        assert False
    except ValueError:
        pass
    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_zero_stock_sku():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    try:
        shop.place("O-ZERO-STK", "BOOK-ZERO", 1, 1000)
        assert False
    except ValueError:
        pass
    assert shop.stock["BOOK-ZERO"] == 0
    assert shop.orders == {}


def test_place_quantity_exceeds_stock():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    try:
        shop.place("O-OVER-STK", "BOOK-A", 6, 1000)
        assert False
    except ValueError:
        pass
    assert shop.stock["BOOK-A"] == 5
    assert shop.orders == {}
```

---

### 2.2 Tekrarlı Sipariş ID Kontrolü (`REQ-O1` — EP & Durum Geçişi)

**Açıklama (EP & Durum Geçişi):** Daha önce kullanılmış bir `order_id` ile tekrar sipariş verilmeye çalışıldığında; önceki sipariş `PLACED`, `SHIPPED` veya `CANCELLED` durumlarından hangisinde olursa olsun `ValueError` fırlatılmalı ve mevcut kayıt/stok bozulmamalıdır.

```python
def test_place_duplicate_order_id_when_placed():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O1", "BOOK-A", 2, 1000)
    stock_before = dict(shop.stock)
    order_before = dict(shop.orders["O1"])

    try:
        shop.place("O1", "BOOK-A", 1, 500)
        assert False
    except ValueError:
        pass

    assert shop.stock == stock_before
    assert shop.orders["O1"] == order_before


def test_place_duplicate_order_id_when_shipped():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O1", "BOOK-A", 2, 1000)
    shop.ship("O1")
    stock_before = dict(shop.stock)
    order_before = dict(shop.orders["O1"])

    try:
        shop.place("O1", "BOOK-A", 1, 500)
        assert False
    except ValueError:
        pass

    assert shop.stock == stock_before
    assert shop.orders["O1"] == order_before


def test_place_duplicate_order_id_when_cancelled():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O1", "BOOK-A", 2, 1000)
    shop.cancel("O1")
    stock_before = dict(shop.stock)
    order_before = dict(shop.orders["O1"])

    try:
        shop.place("O1", "BOOK-A", 1, 500)
        assert False
    except ValueError:
        pass

    assert shop.stock == stock_before
    assert shop.orders["O1"] == order_before
```

---

### 2.3 Geçerli Sipariş Sınırları ve Toplam Hesabı (`REQ-O1`, `REQ-O2` — BVA)

**Açıklama (BVA):** En küçük geçerli değerler (`qty=1, unit_price=1`), stoktan bir eksik (`qty = stock - 1`) ve stoğun tamamını tüketen (`qty == stock`) sınırlar test edilir. Başlangıç kodundaki `DEF-2` hatası (`quantity >= stock` yerine `>` olması gerekir) `qty == stock` testleriyle yakalanmıştır.

```python
def test_place_minimum_valid_quantity_and_unit_price():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    total = shop.place("O-MIN", "BOOK-A", 1, 1)

    assert total == 1001  # subtotal=1, indirim=0, standart kargo=1000
    assert shop.stock["BOOK-A"] == 4
    assert shop.orders["O-MIN"] == {
        "sku": "BOOK-A",
        "quantity": 1,
        "total": 1001,
        "status": "PLACED",
    }


def test_place_quantity_equal_to_stock_minus_one():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    total = shop.place("O-STK-MINUS-1", "BOOK-A", 4, 2500, premium=True)

    # subtotal=10000 -> %15 indirim=1500, premium kargo=500 -> toplam=9000
    assert total == 9000
    assert shop.stock["BOOK-A"] == 1
    assert shop.orders["O-STK-MINUS-1"]["status"] == "PLACED"
    assert shop.orders["O-STK-MINUS-1"]["total"] == 9000


def test_place_quantity_exactly_equal_to_stock():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    total = shop.place("O-EXACT-STK", "BOOK-A", 5, 3000, coupon=True, express=True)

    # subtotal=15000 -> %5 indirim=750, ucretsiz kargo=0 -> toplam=14250
    assert total == 14250
    assert shop.stock["BOOK-A"] == 0
    assert shop.orders["O-EXACT-STK"]["status"] == "PLACED"
    assert shop.orders["O-EXACT-STK"]["total"] == 14250


def test_place_single_unit_stock_exact_match():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    total = shop.place("O-ONE", "BOOK-ONE", 1, 2000, express=True)

    # subtotal=2000 -> %0 indirim, ekspres kargo=1500 -> toplam=3500
    assert total == 3500
    assert shop.stock["BOOK-ONE"] == 0
    assert shop.orders["O-ONE"]["status"] == "PLACED"
```

---

### 2.4 Geçerli Durum Geçişleri (`REQ-O3` — Durum Geçişi)

**Açıklama (Durum Geçişi):** `PLACED` durumundaki bir siparişin `SHIPPED` durumuna geçerken stoğu değiştirmediği, `CANCELLED` durumuna geçerken ise ayrılan stoğu geri yüklediği doğrulanır.

```python
def test_ship_placed_order():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-SHIP", "BOOK-A", 3, 2000)
    assert shop.stock["BOOK-A"] == 2

    shop.ship("O-SHIP")

    assert shop.orders["O-SHIP"]["status"] == "SHIPPED"
    assert shop.stock["BOOK-A"] == 2


def test_cancel_placed_order_restores_stock():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-CAN", "BOOK-A", 3, 2000)
    assert shop.stock["BOOK-A"] == 2

    shop.cancel("O-CAN")

    assert shop.orders["O-CAN"]["status"] == "CANCELLED"
    assert shop.stock["BOOK-A"] == 5
```

---

### 2.5 Bilinmeyen Siparişler ve Bitiş Durumlarından Geçersiz Geçişler (`REQ-O4` — Durum Geçişi)

**Açıklama (Durum Geçişi):** Var olmayan bir sipariş ID'sinde `KeyError`, bitiş (terminal) durumları olan `SHIPPED` ve `CANCELLED` üzerinden tekrar `ship` veya `cancel` çağrıldığında ise `ValueError` fırlatıldığı ve stoğun bozulmadığı test edilir. Başlangıç kodundaki `DEF-3` hatası (`SHIPPED` siparişin iptal edilebilmesi) burada yakalanmıştır.

```python
def test_ship_unknown_order_raises_key_error():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    try:
        shop.ship("UNKNOWN-ID")
        assert False
    except KeyError:
        pass
    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_cancel_unknown_order_raises_key_error():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    try:
        shop.cancel("UNKNOWN-ID")
        assert False
    except KeyError:
        pass
    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_ship_already_shipped_order_raises_value_error():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-S2", "BOOK-A", 2, 2000)
    shop.ship("O-S2")

    try:
        shop.ship("O-S2")
        assert False
    except ValueError:
        pass

    assert shop.orders["O-S2"]["status"] == "SHIPPED"
    assert shop.stock["BOOK-A"] == 3


def test_cancel_shipped_order_raises_value_error():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-SC", "BOOK-A", 2, 2000)
    shop.ship("O-SC")

    try:
        shop.cancel("O-SC")
        assert False
    except ValueError:
        pass

    assert shop.orders["O-SC"]["status"] == "SHIPPED"
    assert shop.stock["BOOK-A"] == 3


def test_ship_cancelled_order_raises_value_error():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-CS", "BOOK-A", 2, 2000)
    shop.cancel("O-CS")

    try:
        shop.ship("O-CS")
        assert False
    except ValueError:
        pass

    assert shop.orders["O-CS"]["status"] == "CANCELLED"
    assert shop.stock["BOOK-A"] == 5


def test_cancel_already_cancelled_order_raises_value_error_no_double_restock():
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-CC", "BOOK-A", 2, 2000)
    shop.cancel("O-CC")
    assert shop.stock["BOOK-A"] == 5

    try:
        shop.cancel("O-CC")
        assert False
    except ValueError:
        pass

    assert shop.orders["O-CC"]["status"] == "CANCELLED"
    assert shop.stock["BOOK-A"] == 5
```

---

### 2.6 Mutasyon Testiyle Eklenen Stok İzolasyon Testi (`REQ-O1`, `REQ-O2` — Mutasyon Kaynaklı)

**Açıklama (Mutasyon Testi):** Mutasyon deneyinde `%100` kod kapsamına rağmen hayatta kalan `M13` mutantını (`self.stock = dict(stock)` yerine `self.stock = stock`) yakalamak için eklendi. `Bookstore`'a verilen başlangıç sözlüğünün dışarıdaki değişikliklerden etkilenmediği ve sipariş verince dışarıdaki sözlüğü bozmadığı doğrulanır.

```python
def test_bookstore_defensively_copies_initial_stock_dict():
    caller_stock = {"BOOK-A": 5}
    store = Bookstore(caller_stock)

    store.place("O-ISO", "BOOK-A", 2, 1000)
    assert store.stock["BOOK-A"] == 3
    assert caller_stock["BOOK-A"] == 5

    caller_stock["BOOK-A"] = 999
    assert store.stock["BOOK-A"] == 3
```
