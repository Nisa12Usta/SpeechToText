import sqlite3
DB_ADI ="asistan.db"

def kayit_ara(anahtar_kelime:str,db_adi:str = DB_ADI)-> list[tuple]:
    with sqlite3.connect(db_adi) as baglanti:
        cursor = baglanti.cursor()
        cursor.execute("""
                SELECT id,category,title,tarih,saat,quantity,priority,durum 
                FROM kayitlar
                WHERE LOWER(title) LIKE LOWER(?) AND durum != 'iptal'
                ORDER BY id DESC
        """,(f"%{anahtar_kelime.strip()}%",),)
        return cursor.fetchall()

def cakisma_varmi(
        tarih:str | None,
        saat:str | None,
        haric_id: int | None = None,
        db_adi: str = DB_ADI,
) -> bool:
    if not tarih or not saat:
        return False
    sorgu = """
        SELECT COUNT(*)
        FROM kayitlar
        WHERE category = 'appointment'
        AND tarih = ? 
        AND saat = ?
        AND durum != 'iptal'
        """
    parametreler : list = [tarih,saat]

    if haric_id is not None:
        sorgu += "AND id !=?"
        parametreler.append(haric_id)
    with sqlite3.connect(db_adi) as baglanti:
        cursor = baglanti.cursor()
        cursor.execute(sorgu,parametreler)
        adet = cursor.fetchone()[0]
        return adet > 0 
    
def kayit_guncelle(
    kayit_id: int,
    yeni_tarih: str | None = None,
    yeni_saat: str | None = None,
    yeni_adet: int | None = None,
    yeni_oncelik: str | None = None,
    yeni_durum: str | None = None,
    db_adi: str = DB_ADI,
) -> bool:
  """Verilen ID'deki kaydın sadece dolu gelen alanlarını günceller."""
  alanlar: list[str] = []
  degerler: list = []

  if yeni_tarih is not None:
    alanlar.append("tarih = ?")
    degerler.append(yeni_tarih)
  if yeni_saat is not None:
    alanlar.append("saat = ?")
    degerler.append(yeni_saat)
  if yeni_adet is not None:
    alanlar.append("quantity = ?")
    degerler.append(yeni_adet)
  if yeni_oncelik is not None:
    alanlar.append("priority = ?")
    degerler.append(yeni_oncelik)
  if yeni_durum is not None:
    alanlar.append("durum = ?")
    degerler.append(yeni_durum)

  if not alanlar:
    return False

  degerler.append(kayit_id)
  sorgu = f"UPDATE kayitlar SET {', '.join(alanlar)} WHERE id = ?"

  with sqlite3.connect(db_adi) as baglanti:
    imlec = baglanti.cursor()
    imlec.execute(sorgu, degerler)
    baglanti.commit()
    return imlec.rowcount > 0


def kayit_iptal_et(kayit_id: int, db_adi: str = DB_ADI) -> bool:
  """Kaydı silmeden durumunu 'iptal' yapar."""
  return kayit_guncelle(kayit_id, yeni_durum="iptal", db_adi=db_adi)

def kayit_kalici_sil(kayit_id: int, db_adi: str = DB_ADI) -> bool:
  """Gerekirse kaydı veritabanından tamamen siler (DELETE)."""
  with sqlite3.connect(db_adi) as baglanti:
    imlec = baglanti.cursor()
    imlec.execute("DELETE FROM kayitlar WHERE id = ?", (kayit_id,))
    baglanti.commit()
    return imlec.rowcount > 0


def guncelle_veya_iptal_isle(veri: dict) -> None:
  """LLM/JSON çıktısına göre UPDATE veya CANCEL akışını yönetir."""
  data = veri.get("data")
  hedef = (veri.get("target_query") or veri.get("title") or "").strip()

  if not hedef:
    print("Hangi kaydın değişeceği anlaşılamadı.")
    return

  bulunanlar = kayit_ara(hedef)
  if not bulunanlar:
    print(f"'{hedef}' ile eşleşen aktif kayıt bulunamadı.")
    return

  # En güncel eşleşen kaydı seç (ileri seviye: birden fazlaysa kullanıcıya sor)
  kayit_id, cat, baslik, tr, st, adet, oncelik, durum = bulunanlar[0]

  if data == "cancel":
    if kayit_iptal_et(kayit_id):
      print(f"İptal edildi: #{kayit_id} - {baslik}")
    return

  if data == "update":
    yeni_tarih = veri.get("date")
    yeni_saat = veri.get("time")
    kontrol_tarih = yeni_tarih or tr
    kontrol_saat = yeni_saat or st

    if cat == "appointment" and cakisma_varmi(
        kontrol_tarih, kontrol_saat, haric_id=kayit_id
    ):
      print(
          f"Çakışma uyarısı! {kontrol_tarih} {kontrol_saat} saatinde başka bir"
          " randevu var."
      )
      return

    guncellendi = kayit_guncelle(
        kayit_id=kayit_id,
        yeni_tarih=yeni_tarih,
        yeni_saat=yeni_saat,
        yeni_adet=veri.get("quantity"),
        yeni_oncelik=veri.get("priority"),
        yeni_durum=veri.get("status"),
    )
    if guncellendi:
      print(f"Güncellendi: #{kayit_id} - {baslik}")

if __name__ == "__main__":
  # Örnek 1: Randevu saatini güncelleme
  guncelle_veya_iptal_isle({
      "data": "update",
      "title": "Diş",
      "date": "2026-12-14",
      "time": "16:30",
  })
  # Örnek 2: Görevi tamamlandı yapma
  guncelle_veya_iptal_isle({
      "data": "update",
      "title": "Tost",
      "quantity": 3,
      "status": "tamamlandi",
  })
  # Örnek 3: Kaydı iptal etme
  guncelle_veya_iptal_isle({
      "data": "cancel",
      "title": "Diş",
  })