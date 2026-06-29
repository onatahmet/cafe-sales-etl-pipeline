import logging
import os
from typing import Any
from typing import Optional
import numpy as np
import pandas as pd

from logging_config import setup_logging

# Proje baslarken harici dosyadaki log ayarlarini ayaga kaldiriyoruz
setup_logging()


class CafeSalesCleaner:
    """Cafe satis verilerini temizlemek, eksik verileri mantiksal ve

    istatistiksel yontemlerle doldurmak ve veriyi analize hazir hale getirmek
    icin kullanilan veri temizleme sinifi.
    """

    def __init__(self, file_path: str) -> None:
        """Sinifi baslatir, sinif ozelinde logger tanimlar ve ham veriyi yukler.

        Args:
            file_path (str): Temizlenecek ham veri (CSV) dosyasinin yolu.
        """
        self.logger = logging.getLogger(self.__class__.__name__)
        self.file_path = file_path
        self.df = self._read_data()

    def _read_data(self) -> Optional[pd.DataFrame]:
        """Veriyi belirtilen CSV dosyasindan guvenli bir sekilde okur.

        Returns:
            pd.DataFrame: Yuklenen veri cercevesi. Hata durumunda None doner.
        """
        try:
            self.logger.info(f"Veri okunmaya baslaniyor: '{self.file_path}'")
            df = pd.read_csv(self.file_path)
            self.logger.info(
                f"Veri basariyla yuklendi. Baslangic Satir Sayisi: {len(df)}"
            )
            return df
        except FileNotFoundError:
            self.logger.critical(f" dosya bulunamadi : {self.file_path}")
            return None
        except Exception as e:
            self.logger.critical(
                f"Dosya okunurken KRiTiK HATA olustu: {e}", exc_info=True
            )
            return None

    def clean_column_names(self) -> None:
        """Sutun isimlerini standartlastirir.

        Tum harfleri kucultur ve bosluklari alt cizgi (_) ile degistirir.
        """
        if self.df is None:
            return
        eski_kolonlar = list(self.df.columns)
        self.df.columns = self.df.columns.str.lower().str.replace(" ", "_")
        self.logger.info(
            f"Kolon isimleri standartlastirildi. Eski: {eski_kolonlar} -> Yeni: {list(self.df.columns)}"
        )

    def report_empty_data_count(self) -> None:
        """Sutun bazinda eksik (NaN) ve bos metin ("") degerlerin sayisini hesaplar

        ve hem konsola hem de log dosyasina raporlar.
        """
        if self.df is None:
            return

        self.logger.info("Kolon bazinda bos deger sayimi raporlaniyor...")
        for column in self.df.columns:
            null_count = self.df[column].isnull().sum()

            # Kolon tipi string veya object ise bos metinleri ("") de eksik kabul et
            if pd.api.types.is_object_dtype(self.df[column]):
                empty_count = (self.df[column] == "").sum()
            else:
                empty_count = 0

            total_empty = null_count + empty_count
            print(f"{column}: {total_empty}")
            self.logger.info(f"-> Rapor | {column}: {total_empty} bos deger")

    def clean_duplicates(self) -> None:
        """Veri setindeki tamamen ayni olan mukerrer (duplicate) satirlari temizler

        ve indeksleri sifirlar.
        """
        if self.df is None:
            return

        before_count = len(self.df)
        self.df = self.df.drop_duplicates().reset_index(drop=True)
        after_count = len(self.df)
        self.logger.info(
            f"Mukerrer satir temizligi yapildi. Silinen satir: {before_count - after_count} | Kalan satir: {after_count}"
        )

    def clean_text_field(self, column_name: str) -> None:
        """Belirtilen metinsel sutundaki verileri standartlastirir.

        Metinleri kucultur, basindaki/sonundaki bosluklari siler, bosluk ve
        tire isaretlerini alt cizgiye cevirir. Gecersiz/hatali degerleri NaN yapar.

        Args:
            column_name (str): Temizlenecek metin sutununun adi.
        """
        if column_name in self.df.columns:
            self.df[column_name] = (
                self.df[column_name]
                .astype("string")
                .str.lower()
                .str.strip()
                .str.replace(" ", "_")
                .str.replace("-", "_")
            )
            hatali_degerler = ["unknown", "error", "", "nan"]
            self.df[column_name] = self.df[column_name].replace(hatali_degerler, np.nan)

    def clean_item_and_transactions(self) -> None:
        """item ve transaction_id sutunlarini temizler, standartlastirir ve eksik
        urun isimlerini fiyat-urun eslesmesi uzerinden tersine muhendislikle
        (Deductive Imputation) kurtarir. Fiyati net olmayanlar 'unknown' olarak
        birakilir.
        """
        if self.df is None:
            return

        self.logger.debug(
            f"islem oncesi 'item' kolonu veri tipi: {self.df['item'].dtype}"
        )

        # 1. transaction_id kolonu veri tipi donusumu
        if "transaction_id" in self.df.columns:
            self.df["transaction_id"] = self.df["transaction_id"].astype("string")

        # 2. item kolonunda temel metin temizligi
        if "item" in self.df.columns:
            self.clean_text_field("item")

            eksik_baslangic = self.df["item"].isna().sum()
            self.logger.info(
                f"'item' sutunundaki ham eksik veri sayisi: {eksik_baslangic}"
            )

            self.df["item"] = self.df["item"].fillna("unknown").astype("string")

            # 3. MANTiKSAL CiKARiM iLE EKSiK VERi KURTARMA (Reverse Engineering)
            if "price_per_unit" in self.df.columns:
                self.logger.info(
                    "Fiyat kolonuna gore mantiksal eksik veri doldurma islemi baslatiliyor..."
                )

                # price per unit satırında strıng deger kalmaması ıcın type donusumu
                if "price_per_unit" in self.df.columns:
                    self.df["price_per_unit"] = pd.to_numeric(
                        self.df["price_per_unit"], errors="coerce"
                    )

                # Belirli benzersiz fiyatlara sahip ve ismi bilinmeyen urunleri tespit etme kosullari
                kosullar = [
                    (self.df["price_per_unit"] == 1.0) & (self.df["item"] == "unknown"),
                    (self.df["price_per_unit"] == 1.5) & (self.df["item"] == "unknown"),
                    (self.df["price_per_unit"] == 2.0) & (self.df["item"] == "unknown"),
                    (self.df["price_per_unit"] == 5.0) & (self.df["item"] == "unknown"),
                ]
                sonuclar = ["cookie", "tea", "coffee", "salad"]

                # Kosullari uygulayarak gizli kalmis urun adlarini kurtarma
                for kosul, yeni_isim in zip(kosullar, sonuclar):
                    kurtarilan_sayisi = kosul.sum()
                    if kurtarilan_sayisi > 0:
                        self.df.loc[kosul, "item"] = yeni_isim
                        self.logger.info(
                            f"Fiyat eslesmesinden {kurtarilan_sayisi} adet satir '{yeni_isim}' olarak kurtarildi."
                        )

                # Nihai durum raporlamasi
                kalan_unknown = (self.df["item"] == "unknown").sum()
                self.logger.info(
                    f"Kurtarma sonrasi net 'unknown' olarak birakilan satir sayisi: {kalan_unknown}"
                )
                self.logger.info(
                    f"Toplam kurtarilan satir sayisi: {eksik_baslangic - kalan_unknown}"
                )

            # Tum atama islemleri bittikten sonra performans icin category yapıyoruz.
            self.df["item"] = self.df["item"].astype("category")

    def clean_numerical_columns(self) -> None:
        """Quantity, price_per_unit ve total_spent sayisal sutunlarini temizler.

        Mantar/hatali string verileri (orn: 'ERROR') ve mantiksal olarak sifir
        olamayacak ticari degerleri NaN yapar. Eksik degerleri kural bazli
        formullerle (Orn: total = quantity * price) ve istatistiksel medyan ile
        doldurur.
        """
        if self.df is None:
            return

        # ERROR iceren satirlari inceleme ve raporlama
        if "quantity" in self.df.columns:
            error_degerler = self.df[self.df["quantity"] == "ERROR"]
            print(f"\n'ERROR' iceren Satir Sayisi: {len(error_degerler)}")

        # Sayisal donusumler (Hatali string ifadeler otomatik olarak NaN tipine zorlanir)
        cols_to_numeric = ["quantity", "price_per_unit", "total_spent"]

        if "quantity" in self.df.columns:
            self.df["quantity"] = pd.to_numeric(self.df["quantity"], errors="coerce")

        for col in ["price_per_unit", "total_spent"]:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(
                    self.df[col], errors="coerce", downcast="float"
                )

        # Ticari olarak 0 olamayacak degerleri NaN'a cekme
        for col in cols_to_numeric:
            if col in self.df.columns:
                sifir_sayisi = (self.df[col] == 0).sum()
                self.logger.info(
                    f"'{col}' kolonundaki hatali 0 sayisi: {sifir_sayisi} (NaN yapiliyor)"
                )
                self.df[col] = self.df[col].replace(0, np.nan)

        # --- RULE-BASED IMPUTATION (Kural Bazli Formul Doldurma) ---
        uc_kolon = self.df[["quantity", "price_per_unit", "total_spent"]]
        self.df["bos_sayisi"] = uc_kolon.isna().sum(axis=1)

        self.logger.info(
            f"Sayisal kolonlardaki bosluk dagilimi:\n{self.df['bos_sayisi'].value_counts()}"
        )

        # Durum 1: Sadece quantity eksikse -> total_spent / price_per_unit
        maske_a = (
            self.df["quantity"].isna()
            & self.df["price_per_unit"].notna()
            & self.df["total_spent"].notna()
        )
        self.logger.info(f"Durum 1 (Eksik Quantity) doldurulan: {maske_a.sum()} satir.")
        self.df.loc[maske_a, "quantity"] = (
            self.df["total_spent"] / self.df["price_per_unit"]
        ).round()

        # Durum 2: Sadece price_per_unit eksikse -> total_spent / quantity
        maske_b = (
            self.df["price_per_unit"].isna()
            & self.df["quantity"].notna()
            & self.df["total_spent"].notna()
        )
        self.logger.info(f"Durum 2 (Eksik Price) doldurulan: {maske_b.sum()} satir.")
        self.df.loc[maske_b, "price_per_unit"] = (
            self.df["total_spent"] / self.df["quantity"]
        )

        # Durum 3: Sadece total_spent eksikse -> quantity * price_per_unit
        maske_c = (
            self.df["total_spent"].isna()
            & self.df["quantity"].notna()
            & self.df["price_per_unit"].notna()
        )
        self.logger.info(f"Durum 3 (Eksik Total) doldurulan: {maske_c.sum()} satir.")
        self.df.loc[maske_c, "total_spent"] = (
            self.df["quantity"] * self.df["price_per_unit"]
        )

        # --- iSTATiSTiKSEL VE VARSAYiLAN DOLDURMALAR ---
        # Kalan bos adetleri minimum perakende satis adedi olan 1 ile dolduruyoruz
        self.df["quantity"] = self.df["quantity"].fillna(1)

        # Kalan bos birim fiyatlari, ilgili urunun medyan (median) fiyatı ile tamamliyoruz
        if "item" in self.df.columns:
            self.df["price_per_unit"] = self.df["price_per_unit"].fillna(
                self.df.groupby("item")["price_per_unit"].transform("median")
            )

        # Guncellenen fiyat ve adetlere gore total_spent alanindaki tum eksikleri kapatiyoruz
        self.df["total_spent"] = self.df["total_spent"].fillna(
            self.df["quantity"] * self.df["price_per_unit"]
        )
        self.df["quantity"] = pd.to_numeric(self.df["quantity"], downcast="integer")

        # Gecici kullanilan yardimci sutunu kaldiriyoruz
        if "bos_sayisi" in self.df.columns:
            self.df = self.df.drop(columns=["bos_sayisi"])
        self.logger.info("Sayisal kolonlarin temizligi ve doldurulmasi bitti.")

    def clean_payment_method(self) -> None:
        """payment_method (odeme yontemi) sutununu temizler, bos degerleri

        'unknown' yapar ve veri tipini string olarak kilitler.
        """
        if self.df is None:
            return

        if "payment_method" in self.df.columns:
            self.clean_text_field("payment_method")
            self.logger.info(
                f"payment_method bos satir sayisi: {self.df['payment_method'].isna().sum()}"
            )

            self.df["payment_method"] = (
                self.df["payment_method"].fillna("unknown").astype("category")
            )
            self.logger.info(
                f"Yeni payment_method veri tipi: {self.df['payment_method'].dtype}"
            )

    def clean_location(self) -> None:
        """location (sube/konum) sutununu metinsel olarak temizler, bos verileri

        'unknown' yapar ve veri tipini category olarak kilitler.
        """
        if self.df is None:
            return

        if "location" in self.df.columns:
            self.clean_text_field("location")
            self.logger.info(
                f"location kolonundaki toplam NaN sayisi: {self.df['location'].isna().sum()}"
            )
            self.df["location"] = (
                self.df["location"].fillna("unknown").astype("category")
            )

    def clean_transaction_date(self) -> None:
        """transaction_date sutunundaki tarih verilerini standart datetime nesnesine
        donusturur. Donusturulemeyen hatali formatlari guvenli bir sekilde NaN (NaT) yapar.
        """
        if self.df is None:
            return

        if "transaction_date" in self.df.columns:
            # İşlemden önceki boş değerleri sayalım ki kaç tane HATALI metnin NaT'a dönüştüğünü bulalım
            eksik_oncesi = self.df["transaction_date"].isna().sum()

            # Dönüşüm işlemi
            self.df["transaction_date"] = pd.to_datetime(
                self.df["transaction_date"], errors="coerce"
            )

            # İşlem sonrası boş (NaT) değerleri sayıp farkı bulalım
            eksik_sonrasi = self.df["transaction_date"].isna().sum()
            hatali_format_sayisi = eksik_sonrasi - eksik_oncesi

            self.logger.info(
                f"transaction_date basariyla donusturuldu. Tip: {self.df['transaction_date'].dtype} | "
                f"Kurtarilamayan hatali format sayisi (NaT yapilan): {hatali_format_sayisi}"
            )

    def get_cleaned_data(self) -> Optional[pd.DataFrame]:
        """Temizlenmis nihai DataFrame'i disariya doner.

        Returns:
            pd.DataFrame: Temizleme adimlarindan gecmis veri seti.
        """
        return self.df

    def clean_csv_convert(self) -> None:
        """Temizlenmis veri setini belirtilen hedef klasore ('data/processed')

        indeks sutunu olmadan guvenli bir sekilde CSV olarak kaydeder.
        """
        hedef_klasor = "data/processed"
        dosya_adi = os.path.join(hedef_klasor, "clean_cafe_sales.csv")

        try:
            os.makedirs(hedef_klasor, exist_ok=True)
            self.df.to_csv(dosya_adi, index=False)
            self.logger.info(f"CSV dosyasi basariyla '{dosya_adi}' olarak kaydedildi.")
        except Exception as e:
            self.logger.error(f"CSV kaydedilirken HATA olustu: {e}")


def main():
    """Temizleme pipeline'ini ardisik ve mantiksal bir sira ile tetikleyen

    ana yurutucu fonksiyon.
    """
    cleaner = CafeSalesCleaner("data/raw/dirty_cafe_sales.csv")

    if cleaner.df is not None:
        # 1. Asama: Yapisal Duzenlemeler
        cleaner.clean_column_names()
        cleaner.clean_duplicates()

        print("\n=== iLK DURUM RAPORU ===")
        cleaner.report_empty_data_count()

        # 2. Asama: Metinsel veri duzeltmesi ve Tersine Muhendislikle Urunleri Kurtarma
        cleaner.clean_item_and_transactions()

        # 3. Asama: Sayisal Verilerin Mantiksal ve istatistiki Formullerle Doldurulmasi
        cleaner.clean_numerical_columns()

        # 4. Asama: Kategorik ve Tarih Alanlarinin Temizligi
        cleaner.clean_payment_method()
        cleaner.clean_location()
        cleaner.clean_transaction_date()

        print("\n=== SON KONTROL RAPORU ===")
        cleaner.report_empty_data_count()
        # TÜM DÖNÜŞÜMLER BİTTİKTEN SONRAKİ VERİ TİPLERİ:
        print("\n=== GÜNCEL VERİ TİPLERİ ===")
        print(cleaner.df.dtypes)
        # 5. Asama: Disari Aktarma
        cleaner.clean_csv_convert()


if __name__ == "__main__":
    main()
