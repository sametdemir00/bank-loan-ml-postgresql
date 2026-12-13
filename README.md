# Bank Personal Loan Modelling — PostgreSQL & Machine Learning Entegrasyonu

Bu proje, ilişkisel bir veritabanı (**PostgreSQL**) ile makine öğrenmesi sınıflandırma modelini (**Random Forest**) bütünleşik çalıştırarak müşteri bazlı bireysel kredi alma olasılığını tahmin eden ve üretilen kredi paketi önerilerini tekrar veritabanına kaydeden **iki yönlü veri ve karar destek hattıdır**.

## Proje Mimarisi

Sistem tek yönlü bir CSV analizi yerine veritabanı merkezli iki yönlü veri akışı uygular:

1. **Veri Aktarımı (`load_data.py`):** 5.000 müşteri ve 14 öznitelikten oluşan *Bank Personal Loan Modelling* veri setini normalize edilmiş PostgreSQL tablolarına (`customers` ve `customer_products`) aktarır.
2. **Sorgulama ve Ön İşleme (`train_and_recommend.py`):** Veriler doğrudan PostgreSQL üzerinden `JOIN` sorgusu ile çekilir; negatif `experience` değerleri temizlenir ve tip dönüşümleri yapılır.
3. **Model Eğitimi ve Değerlendirme:** `RandomForestClassifier` modeli eğitilir ve test seti üzerinde **Accuracy, Precision, Recall ve F1-Score** metrikleri hesaplanır.
4. **Geri Yazma (Write-Back):** Modelin ürettiği kredi alma olasılığı (`loan_probability`), teklif durumu (`recommended_offer`) ve gelir/olasılık bazlı paket önerisi (`recommended_package`) `loan_recommendations` tablosuna kaydedilir.

## Veritabanı Tasarımı

Veri tekrarını önlemek ve ham müşteri verisi ile model tahminlerini ayırmak için 3 tablolu ilişkisel şema kullanılmıştır:

* **`customers`:** Müşterinin demografik ve finansal öznitelikleri (`customer_id` PK, `age`, `experience`, `income`, `zip_code`, `family_size`, `cc_avg`, `education`).
* **`customer_products`:** Müşterinin mevcut banka ürünleri ve kredi geçmişi (`product_record_id` PK, `customer_id` FK, `mortgage`, `personal_loan`, `securities_account`, `cd_account`, `online_banking`, `credit_card`).
* **`loan_recommendations`:** Model tahmin sonuçları ve önerilen paketler (`recommendation_id` PK, `customer_id` FK, `model_name`, `loan_probability`, `recommended_offer`, `recommended_package`, `created_at`).

Sorgu performansını artırmak için yabancı anahtarlar ve paket sütunu üzerinde B-Tree indeksler (`idx_customer_products_customer_id`, `idx_loan_recommendations_customer_id`, `idx_loan_recommendations_package`) tanımlanmıştır.

## Kurulum ve Çalıştırma

### Gereksinimler
* Docker & Docker Compose
* Python 3.10+

### 1. PostgreSQL Konteynerini Ayağa Kaldırma
Proje dizininde aşağıdaki komutu çalıştırın. Konteyner ilk başlatıldığında `schema.sql` dosyasını otomatik çalıştırarak tabloları ve indeksleri oluşturur:

```bash
docker compose up -d