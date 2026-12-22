import sqlite3

DB_NAME = "asistan.db"


def veri_tabani_hazirla(db_name: str = DB_NAME) -> None:
  with sqlite3.connect(db_name) as baglanti:
    cursor = baglanti.cursor()
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS kayitlar (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                tarih TEXT,
                saat TEXT,
                quantity INTEGER,
                priority TEXT,
                durum TEXT DEFAULT 'bekliyor'
            )
        """)


def kayit_ekle(veri: dict, db_name: str = DB_NAME) -> int:
  category = veri.get("category") or "task"
  title = veri.get("title")

  if not title:
    raise ValueError("Kayıt eklemek için 'title' alanı gereklidir.")

  # Hem 'entities' alt sözlüğünü hem de doğrudan üst seviye anahtarları destekler
  entities = veri.get("entities") or {}
  tarih = entities.get("date") if "date" in entities else veri.get("date")
  saat = entities.get("time") if "time" in entities else veri.get("time")
  quantity = (
      entities.get("quantity")
      if "quantity" in entities
      else veri.get("quantity")
  )
  priority = (
      (entities.get("priority") if "priority" in entities else veri.get("priority"))
      or "medium"
  )

  with sqlite3.connect(db_name) as baglanti:
    cursor = baglanti.cursor()
    cursor.execute(
        """
            INSERT INTO kayitlar
            (category, title, tarih, saat, quantity, priority, durum)
            VALUES (?, ?, ?, ?, ?, ?, 'bekliyor')
        """,
        (category, title, tarih, saat, quantity, priority),
    )
    baglanti.commit()
    return cursor.lastrowid


def kayitlari_listele(
    category: str | None = None,
    tarih: str | None = None,
    db_name: str = DB_NAME,
) -> list[tuple]:
  sorgu = """
        SELECT id, category, title, tarih, saat, quantity, priority, durum
        FROM kayitlar
        WHERE 1=1
    """
  parametreler: list = []

  if category:
    sorgu += " AND category = ?"
    parametreler.append(category)

  if tarih:
    sorgu += " AND tarih = ?"
    parametreler.append(tarih)

  sorgu += " ORDER BY tarih, id DESC"

  with sqlite3.connect(db_name) as baglanti:
    cursor = baglanti.cursor()
    cursor.execute(sorgu, parametreler)
    return cursor.fetchall()


def json_ile_calistir(veri: dict, db_name: str = DB_NAME) -> None:
  islem = veri.get("data")
  entities = veri.get("entities") or {}

  if islem == "create":
    if veri.get("missing_fields"):
      print("Eksik alanları doldurun")
      return
    yeni_id = kayit_ekle(veri, db_name=db_name)
    print(f"Kaydedildi id: {yeni_id}")

  elif islem == "list":
    tarih = entities.get("date") if "date" in entities else veri.get("date")
    kayitlar = kayitlari_listele(
        category=veri.get("category"),
        tarih=tarih,
        db_name=db_name,
    )
    if not kayitlar:
      print("Kayıt bulunamadı")
      return

    print("******** Kayıtlar **********")
    for id_no, category, title, tarih, saat, quantity, priority, durum in kayitlar:
      print(
          f"id: {id_no}, category: {category}, title: {title}, "
          f"tarih: {tarih}, saat: {saat}, quantity: {quantity}, "
          f"priority: {priority}, durum: {durum}"
      )
  else:
    print(f"Bu hafta '{islem}' işleme eklenmedi")


if __name__ == "__main__":
  veri_tabani_hazirla()

  # Örnek 1: Randevu ekleme
  ornek_ekle = {
      "data": "create",
      "category": "appointment",
      "title": "Diş randevusu",
      "date": "2026-12-14",
      "time": "15:30",
      "quantity": None,
      "priority": "high",
      "missing_fields": [],
  }
  json_ile_calistir(ornek_ekle)

  # Örnek 2: Sipariş ekleme
  ornek_siparis = {
      "data": "create",
      "category": "order",
      "title": "Tost",
      "date": "2026-12-13",
      "time": None,
      "quantity": 2,
      "priority": None,
      "missing_fields": [],
  }
  json_ile_calistir(ornek_siparis)

  # Örnek 3: Tüm kayıtları listeleme
  json_ile_calistir({
      "data": "list",
      "category": None,
      "date": None,
  })