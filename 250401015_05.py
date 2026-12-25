"""Yerel TCP bağlantı sonucunu kurallar.json içindeki kararla karşılaştırır.

Proje klasöründe `python 250401015_05.py` komutuyla çalıştırın.
Program kuralları bu dosyanın bulunduğu klasörden okur ve sonucu aynı
klasördeki rapor.json dosyasına yazar. Yeni sonuç önceki raporun yerini alır.
"""

import json
import socket
from pathlib import Path


def kural_bul(kurallar, ip, port):
    for kural in kurallar:
        if kural["ip"] == ip and kural["port"] == port:
            return kural["karar"]
    return "ENGELLENDİ"


def baglanti_dene(ip, port):
    try:
        with socket.create_connection((ip, port), timeout=2):
            return "BAĞLANTI KURULDU", "TCP bağlantısı başarılı."
    except ConnectionRefusedError:
        return "BAĞLANTI KURULAMADI", "Bağlantı reddedildi."
    except socket.timeout:
        return "BAĞLANTI KURULAMADI", "Bağlantı zaman aşımına uğradı."
    except OSError as hata:
        return "BELİRSİZ", str(hata)


def degerlendir(karar, durum):
    if durum == "BELİRSİZ":
        return None, "Medium", "Ağ ve sistem hatasını inceleyip testi tekrarlayın."
    if karar == "İZİN VERİLDİ":
        if durum == "BAĞLANTI KURULDU":
            return True, "Low", "Mevcut kuralı koruyun."
        return False, "Medium", "Servisin çalıştığını ve güvenlik duvarı kurallarını kontrol edin."
    if durum == "BAĞLANTI KURULAMADI":
        return True, "Low", "Engelleme kuralını koruyun; gerçek güvenlik duvarı ayarlarını doğrulayın."
    return False, "High", "Erişime açık portu ve gerçek güvenlik duvarı kuralını kontrol edin."


def main():
    try:
        klasor = Path(__file__).resolve().parent
        rapor_yolu = klasor / "rapor.json"
        with (klasor / "kurallar.json").open("r", encoding="utf-8") as dosya:
            kurallar = json.load(dosya)
        ip = input("Hedef IP (127.x.x.x): ").strip()
        port = int(input("Hedef port: "))
        socket.inet_pton(socket.AF_INET, ip)
        if not ip.startswith("127.") or not 1 <= port <= 65535:
            print("Yalnızca yerel IPv4 loopback adresleri ve geçerli portlar kullanılabilir.")
            return
        karar = kural_bul(kurallar, ip, port)
        durum, ayrinti = baglanti_dene(ip, port)
        tutarli, severity, oneri = degerlendir(karar, durum)
        rapor = {
            "ip": ip,
            "port": port,
            "kural_karari": karar,
            "socket_sonucu": durum,
            "socket_ayrintisi": ayrinti,
            "tutarli": tutarli,
            "tutarsizlik": None if tutarli is None else not tutarli,
            "severity": severity,
            "öneri": oneri
        }
        with rapor_yolu.open("w", encoding="utf-8") as dosya:
            json.dump(rapor, dosya, ensure_ascii=False, indent=4)
        print(json.dumps(rapor, ensure_ascii=False, indent=4))
        print(f"Rapor {rapor_yolu} dosyasına kaydedildi.")
    except (OSError, ValueError, TypeError, KeyError) as hata:
        print("Girdi veya dosya hatası:", hata)


if __name__ == "__main__":
    main()
