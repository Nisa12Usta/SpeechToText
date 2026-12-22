from datetime import date
import json
import os
from typing import Any
from xmlrpc import client
from google import genai
from google.genai import types
from hafta1_2_data_schema import CategoryType , Entities  ,PriorityType ,ParsedData , detect_missing_fields

ValidDataType = ["create","list","update","cancel"]
ValidCategoryType = ["task","appointment","order"]
ValidPriorityType = ["low","medium","high"]
DefaultGeminiModel = "gemini-3.5-flash-lite"


def build_system_promt(today_str:str) -> str:
    return f"""
        Sen bir görev, randevu ve sipariş asistanının niyet ve varlık ayrıştırıcısısın.
        Bugünün tarihi: {today_str}

        Görevin, kullanıcının Türkçe komutunu analiz edip YALNIZCA aşağıdaki JSON yapısıyla yanıt vermektir:
        {{
        "intent": "create | list | update | cancel | unknown",
        "category": "task | appointment | order | unknown",
        "entities": {{
            "title": "string veya null",
            "date": "YYYY-MM-DD veya null",
            "time": "HH:MM (24 saat) veya null",
            "quantity": "pozitif tam sayı veya null",
            "priority": "low | medium | high veya null",
            "target_query": "güncelleme/iptal için hedef ifade veya null"
        }}
        }}

        Kurallar:
        1. Açıklama, selamlama veya ek metin yazma; yalnızca geçerli JSON üret.
        2. "bugün", "yarın", "haftaya pazartesi" gibi ifadeleri {today_str} baz alarak YYYY-MM-DD formatına çevir. Tarih yoksa null yap.
        3. Saatleri 24 saatlik HH:MM formatına çevir (örnek: "öğleden sonra 3" -> "15:00"). Saat yoksa null yap.
        4. Sipariş miktarı açıkça belirtilmemişse quantity değerini null yap.
        5. Emin olmadığın bilgiyi uydurma; null bırak.
        """.strip()

def komutu_json_cevir(metin:str) -> dict:
    api_key = "AQ.Ab8RN6LvofmQK68Ld20rgZBNsPBgTmUCc65cobBWOUbf-bhLIQ"
    client = genai.Client(api_key=api_key)
    bugun = date.today().isoformat()
    cevap = client.models.generate_content(
        model=DefaultGeminiModel,
        contents=f"komut: {metin}",
        config=types.GenerateContentConfig(
            system_instruction=build_system_promt(bugun),
            response_mime_type="application/json",
            temperature=0.1,
        )
)
    ham_metin = (cevap.text or "").strip()
    try:
        veri = json.loads(ham_metin)
    except json.JSONDecodeError:
        print("uyarı geçerli bir JSON gelmedi")
        return {"data": "unknown","category":"unknown","titles":"None"}
    eksikler = []
    if veri.get("data") == "create":
        if not veri["entities"].get("title"):
            eksikler.append("title")
        if veri.get ("category") == "appointment" and not veri.get("time"):
            eksikler.append("time")
        if veri.get ("category") == "appointment" and not veri.get("date"):
            eksikler.append("date")
    veri["missing_fields"] = eksikler
    return veri

if __name__ == "__main__":
    ornek_cumleler = [
        "Yarın saat 15:30'a diş randevusu ekle",
        "Kantinden 2 tane tost şipariş et",
        "Yarın randevu ekle"
    ]

    for cumle in ornek_cumleler:
        cikti = komutu_json_cevir(cumle)
        print("Giriş cümlesi:", cumle)
        print("------------------------------")
        print(json.dumps(cikti,ensure_ascii=False,indent=2))
        print("#########################################")



