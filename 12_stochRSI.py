import os
from datetime import datetime
import warnings

import pandas as pd
import pandas_ta as ta
import requests
import yfinance as yf
from tqdm import tqdm

warnings.filterwarnings("ignore")
# ============================================================
# ⚙️ TELEGRAM AYARLARI (GitHub Secrets'tan okunur)
# ============================================================
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID   = os.environ.get("TELEGRAM_CHAT_ID", "")
# ============================================================

telegram_session = requests.Session()


# ---------------------- TELEGRAM ----------------------
def send_telegram_message(text, parse_mode="HTML"):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True,
    }
    try:
        r = telegram_session.post(url, data=payload, timeout=30)
        if not r.ok:
            print(f"⚠️ Telegram yanıtı: {r.status_code} - {r.text[:200]}")
        return r.ok
    except Exception as e:
        print(f"⚠️ Telegram mesaj hatası: {e}")
        return False


def send_telegram_document(file_path, caption=""):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendDocument"
    try:
        with open(file_path, "rb") as f:
            files = {"document": f}
            data = {"chat_id": TELEGRAM_CHAT_ID, "caption": caption, "parse_mode": "HTML"}
            r = telegram_session.post(url, files=files, data=data, timeout=120)
        if not r.ok:
            print(f"⚠️ Telegram dosya yanıtı: {r.status_code} - {r.text[:200]}")
        return r.ok
    except Exception as e:
        print(f"⚠️ Telegram dosya hatası: {e}")
        return False

HISSELER = [
    "A1CAP", "A1YEN", "ACSEL", "ADEL", "ADESE", "ADGYO", "AEFES", "AFYON", "AGESA", "AGHOL",
    "AGROT", "AGYO", "AHGAZ", "AHSGY", "AKBNK", "AKCNS", "AKENR", "AKFGY", "AKFIS", "AKFYE",
    "AKGRT", "AKHAN", "AKMGY", "AKSA", "AKSEN", "AKSGY", "AKSUE", "AKYHO", "ALARK", "ALBRK",
    "ALCAR", "ALCTL", "ALFAS", "ALGYO", "ALKA", "ALKIM", "ALKLC", "ALTNY", "ALVES", "ANELE",
    "ANGEN", "ANHYT", "ANSGR", "ARASE", "ARCLK", "ARDYZ", "ARENA", "ARFYE", "ARMGD", "ARSAN",
    "ARTMS", "ARZUM", "ASELS", "ASGYO", "ASTOR", "ASUZU", "ATAGY", "ATAKP", "ATATP", "ATATR",
    "ATEKS", "ATLAS", "AVGYO", "AVHOL", "AVOD", "AVPGY", "AVTUR", "AYCES", "AYDEM", "AYEN",
    "AYGAZ", "AZTEK", "BAGFS", "BAHKM", "BAKAB", "BALSU", "BANVT", "BARMA", "BASGZ", "BAYRK",
    "BEGYO", "BERA", "BESLR", "BEYAZ", "BFREN", "BIENY", "BIGCH", "BIGEN", "BIGTK", "BIMAS",
    "BINBN", "BINHO", "BIOEN", "BIZIM", "BJKAS", "BLCYT", "BLUME", "BMSCH", "BMSTL", "BNTAS",
    "BOBET", "BORLS", "BORSK", "BOSSA", "BRISA", "BRKSN", "BRKVY", "BRLSM", "BRMEN", "BRSAN",
    "BRYAT", "BSOKE", "BTCIM", "BUCIM", "BULGS", "BURCE", "BURVA", "BVSAN", "BYDNR", "CANTE",
    "CASA", "CATES", "CCOLA", "CELHA", "CEMAS", "CEMTS", "CEMZY", "CEOEM", "CGCAM", "CIMSA",
    "CLEBI", "CMBTN", "CMENT", "CONSE", "COSMO", "CRDFA", "CRFSA", "CUSAN", "CVKMD", "CWENE",
    "DAGI", "DAPGM", "DARDL", "DCTTR", "DENGE", "DERHL", "DERIM", "DESA", "DESPC", "DEVA",
    "DGATE", "DGGYO", "DGNMO", "DITAS", "DMRGD", "DMSAS", "DNISI", "DOAS", "DOCO", "DOFER",
    "DOFRB", "DOGUB", "DOHOL", "DOKTA", "DSTKF", "DUNYH", "DURDO", "DURKN", "DYOBY", "DZGYO",
    "EBEBK", "ECILC", "ECOGR", "ECZYT", "EDATA", "EDIP", "EFOR", "EGEEN", "EGEGY", "EGEPO",
    "EGGUB", "EGPRO", "EGSER", "EKGYO", "EKIZ", "EKOS", "EKSUN", "ELITE", "EMKEL", "ENDAE",
    "ENERY", "ENJSA", "ENKAI", "ENSRI", "ENTRA", "EPLAS", "ERBOS", "ERCB", "EREGL", "ERSU",
    "ESCAR", "ESCOM", "ESEN", "ETILR", "ETYAT", "EUHOL", "EUKYO", "EUPWR", "EUREN", "EUYO",
    "EYGYO", "FADE", "FENER", "FLAP", "FMIZP", "FONET", "FORMT", "FORTE", "FRIGO", "FRMPL",
    "FROTO", "FZLGY", "GARAN", "GARFA", "GEDIK", "GEDZA", "GENIL", "GENTS", "GEREL", "GESAN",
    "GIPTA", "GLBMD", "GLCVY", "GLRMK", "GLRYH", "GLYHO", "GMTAS", "GOKNR", "GOLTS", "GOODY",
    "GOZDE", "GRNYO", "GRSEL", "GRTHO", "GSDDE", "GSDHO", "GSRAY", "GUBRF", "GUNDG", "GWIND",
    "GZNMI", "HALKB", "HATEK", "HATSN", "HDFGS", "HEDEF", "HEKTS", "HKTM", "HLGYO", "HOROZ",
    "HRKET", "HTTBT", "HUBVC", "HUNER", "HURGZ", "ICBCT", "ICUGS", "IDGYO", "IEYHO", "IHAAS",
    "IHEVA", "IHGZT", "IHLAS", "IHLGM", "IHYAY", "IMASM", "INDES", "INFO", "INGRM", "INTEM",
    "INVEO", "INVES", "ISBIR", "ISBTR", "ISCTR", "ISDMR", "ISFIN", "ISGSY", "ISGYO", "ISKPL",
    "ISKUR", "ISMEN", "ISSEN", "ISYAT", "IZENR", "IZFAS", "IZINV", "IZMDC", "JANTS", "KAPLM",
    "KAREL", "KARSN", "KARTN", "KATMR", "KAYSE", "KBORU", "KCAER", "KCHOL", "KENT", "KERVN",
    "KFEIN", "KGYO", "KIMMR", "KLGYO", "KLKIM", "KLMSN", "KLNMA", "KLRHO", "KLSER", "KLSYN",
    "KLYPV", "KMPUR", "KNFRT", "KOCMT", "KONKA", "KONTR", "KONYA", "KOPOL", "KORDS", "KOTON",
    "KRDMA", "KRDMB", "KRDMD", "KRGYO", "KRONT", "KRPLS", "KRSTL", "KRTEK", "KRVGD", "KSTUR",
    "KTLEV", "KTSKR", "KUTPO", "KUYAS", "KZBGY", "KZGYO", "LIDER", "LIDFA", "LILAK", "LINK",
    "LKMNH", "LMKDC", "LOGO", "LRSHO", "LUKSK", "LYDHO", "LYDYE", "MAALT", "MACKO", "MAGEN",
    "MAKIM", "MAKTK", "MANAS", "MARBL", "MARKA", "MARMR", "MARTI", "MAVI", "MEDTR", "MEGAP",
    "MEGMT", "MEKAG", "MEPET", "MERCN", "MERIT", "MERKO", "METRO", "MEYSU", "MGROS", "MHRGY",
    "MIATK", "MNDRS", "MNDTR", "MOBTL", "MOGAN", "MOPAS", "MPARK", "MRGYO", "MRSHL", "MSGYO",
    "MTRKS", "MZHLD", "NATEN", "NETAS", "NETCD", "NIBAS", "NTGAZ", "NTHOL", "NUGYO", "NUHCM",
    "OBAMS", "OBASE", "ODAS", "ODINE", "OFSYM", "ONCSM", "ONRYT", "ORCAY", "ORGE", "OSMEN",
    "OSTIM", "OTKAR", "OTTO", "OYAKC", "OYAYO", "OYLUM", "OYYAT", "OZATD", "OZGYO", "OZKGY",
    "OZRDN", "OZSUB", "OZYSR", "PAGYO", "PAHOL", "PAMEL", "PAPIL", "PARSN", "PASEU", "PATEK",
    "PCILT", "PEKGY", "PENGD", "PENTA", "PETKM", "PETUN", "PGSUS", "PINSU", "PKART", "PKENT",
    "PLTUR", "PNLSN", "PNSUT", "POLHO", "POLTK", "PRDGS", "PRKAB", "PRKME", "PRZMA", "PSDTC",
    "PSGYO", "QNBFK", "QNBTR", "QUAGR", "RALYH", "RAYSG", "REEDR", "RGYAS", "RNPOL", "RODRG",
    "RTALB", "RUBNS", "RUZYE", "RYGYO", "RYSAS", "SAFKR", "SAHOL", "SAMAT", "SANEL", "SANFM",
    "SANKO", "SARKY", "SASA", "SAYAS", "SDTTR", "SEGMN", "SEGYO", "SEKFK", "SEKUR", "SELEC",
    "SELVA", "SERNT", "SEYKM", "SILVR", "SISE", "SKBNK", "SKTAS", "SKYLP", "SKYMD", "SMART",
    "SMRTG", "SMRVA", "SNGYO", "SNICA", "SNPAM", "SOKE", "SOKM", "SONME", "SRVGY", "SUNTK",
    "SURGY", "SUWEN", "TABGD", "TARKM", "TATEN", "TATGD", "TAVHL", "TBORG", "TCELL", "TCKRC",
    "TDGYO", "TEHOL", "TEKTU", "TERA", "TEZOL", "TGSAS", "THYAO", "TKFEN", "TKNSA", "TLMAN",
    "TMPOL", "TMSN", "TNZTP", "TOASO", "TRALT", "TRCAS", "TRENJ", "TRGYO", "TRHOL", "TRILC",
    "TRMET", "TSGYO", "TSKB", "TSPOR", "TTKOM", "TTRAK", "TUCLK", "TUKAS", "TUPRS", "TUREX",
    "TURGG", "TURSG", "UCAYM", "UFUK", "ULAS", "ULKER", "ULUFA", "ULUSE", "ULUUN", "UNLU",
    "USAK", "VAKBN", "VAKFA", "VAKFN", "VAKKO", "VANGD", "VBTYZ", "VERTU", "VERUS", "VESBE",
    "VESTL", "VKFYO", "VKGYO", "VKING", "VRGYO", "VSNMD", "YAPRK", "YATAS", "YAYLA", "YEOTK",
    "YESIL", "YGGYO", "YGYO", "YIGIT", "YKBNK", "YKSLN", "YUNSA", "YYAPI", "YYLGD", "ZEDUR",
    "ZERGY", "ZGYO", "ZOREN", "ZRGYO",
]

SONUC_SUTUNLARI = [
    "Hisse",
    "Son_Fiyat",
    "StochRSI_K",
    "StochRSI_D",
    "Hacim_Degisim_Yuzde",
    "AL_Durumu",
]


def scan_stoch_rsi():
    k_cross_zero_results = []
    k_cross_d_results = []
    k_cross_20_results = []
    k_cross_50_results = []
    all_status_results = {}

    print("Günlük Stokastik RSI taraması başlatılıyor...")

    for symbol in tqdm(HISSELER, desc="Hisseler taranıyor"):
        try:
            data = yf.download(
                f"{symbol}.IS",
                period="1y",
                interval="1d",
                auto_adjust=True,
                progress=False,
            )
            if data.empty:
                continue
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.get_level_values(0)
            if len(data) < 35:
                continue

            stoch_rsi = ta.stochrsi(
                data["Close"],
                length=14,
                rsi_length=14,
                k=3,
                d=3,
            )
            if stoch_rsi is None or stoch_rsi.empty or stoch_rsi.shape[1] < 2:
                continue

            data["StochRSI_K"] = stoch_rsi.iloc[:, 0]
            data["StochRSI_D"] = stoch_rsi.iloc[:, 1]
            current = data.iloc[-1]
            previous = data.iloc[-2]

            values = (
                current["StochRSI_K"],
                current["StochRSI_D"],
                previous["StochRSI_K"],
                previous["StochRSI_D"],
                current["Close"],
                current["Volume"],
                previous["Volume"],
            )
            if not all(pd.notna(value) for value in values):
                continue

            current_k, current_d, previous_k, previous_d = map(float, values[:4])
            close = float(values[4])
            current_volume = float(values[5])
            previous_volume = float(values[6])
            volume_change = (
                round((current_volume - previous_volume) / previous_volume * 100, 2)
                if previous_volume != 0
                else None
            )
            result = {
                "Hisse": symbol,
                "Son_Fiyat": round(close, 2),
                "StochRSI_K": round(current_k, 2),
                "StochRSI_D": round(current_d, 2),
                "Hacim_Degisim_Yuzde": volume_change,
            }

            statuses = []
            if current_k > 0 and previous_k <= 0:
                statuses.append("0'ı Yukarı Kesti")
                k_cross_zero_results.append(
                    {**result, "AL_Durumu": "0'ı Yukarı Kesti"}
                )
            if current_k > current_d and previous_k <= previous_d:
                statuses.append("K, D'yi Yukarı Kesti")
                k_cross_d_results.append(
                    {**result, "AL_Durumu": "K, D'yi Yukarı Kesti"}
                )
            if current_k > 20 and previous_k <= 20:
                statuses.append("20'yi Yukarı Kesti")
                k_cross_20_results.append(
                    {**result, "AL_Durumu": "20'yi Yukarı Kesti"}
                )
            if current_k > 50 and previous_k <= 50:
                statuses.append("50'yi Yukarı Kesti")
                k_cross_50_results.append(
                    {**result, "AL_Durumu": "50'yi Yukarı Kesti"}
                )
            if statuses:
                all_status_results[symbol] = {
                    **result,
                    "AL_Durumu": " | ".join(statuses),
                }
        except Exception as error:
            print(f"\n{symbol} taranırken hata oluştu: {error}")

    output_file = f"STOCH_RSI_TARAMA_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    with pd.ExcelWriter(output_file, engine="xlsxwriter") as writer:
        sheets = [
            ("AL_Durumlari", list(all_status_results.values())),
            ("K_0_Ustune", k_cross_zero_results),
            ("K_D_Al", k_cross_d_results),
            ("K_20_Ustune", k_cross_20_results),
            ("K_50_Ustune", k_cross_50_results),
        ]

        for sheet_name, rows in sheets:
            df = pd.DataFrame(rows, columns=SONUC_SUTUNLARI)
            df.to_excel(writer, index=False, sheet_name=sheet_name)
            worksheet = writer.sheets[sheet_name]
            workbook = writer.book

            header_format = workbook.add_format({
                "font_name": "Consolas",
                "font_size": 8,
                "bold": True,
                "bg_color": "#1F4E78",
                "font_color": "#FFFFFF",
                "align": "center",
            })
            body_format = workbook.add_format({
                "font_name": "Consolas",
                "font_size": 8,
                "align": "center",
            })

            for column_index, column_name in enumerate(df.columns):
                worksheet.write(0, column_index, column_name, header_format)

            worksheet.autofilter(0, 0, len(df), len(df.columns) - 1)
            worksheet.freeze_panes(1, 0)
            worksheet.set_column(
                0, len(df.columns) - 1, 16, body_format
            )
            worksheet.set_column(0, 0, 12, body_format)
            worksheet.set_column(5, 5, 34, body_format)

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        raise RuntimeError(
            "Telegram gönderimi için TELEGRAM_BOT_TOKEN ve TELEGRAM_CHAT_ID "
            "GitHub Actions secrets olarak ayarlanmalı."
        )
    if not send_telegram_document(
        output_file,
        caption=f"StochRSI taraması tamamlandı. Sinyalli hisse sayısı: {len(all_status_results)}",
    ):
        raise RuntimeError("StochRSI Excel raporu Telegram'a gönderilemedi.")

    print(f"\nTarama tamamlandı. Rapor kaydedildi ve Telegram'a gönderildi: {output_file}")
    print(f"K'nın 0'ı yukarı kestiği hisseler: {len(k_cross_zero_results)}")
    print(f"K'nın D'yi yukarı kestiği hisseler: {len(k_cross_d_results)}")
    print(f"K'nın 20'yi yukarı kestiği hisseler: {len(k_cross_20_results)}")
    print(f"K'nın 50'yi yukarı kestiği hisseler: {len(k_cross_50_results)}")


if __name__ == "__main__":
    scan_stoch_rsi()
