import os
import time
import threading
import webbrowser
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI(title="Film / Dizi Tavsiye Botu")


class AdviceRequest(BaseModel):
    tip: str
    kategori: str
    ruh_hali: str | None = None
    platform: str | None = None
    kisitlar: str | None = None


@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Film / Dizi Tavsiye Botu</title>
  <style>
    :root{
      --bg:#0b1020; --card:#121a33; --muted:#93a4c7; --text:#e9eefc;
      --border:rgba(255,255,255,.08); --shadow:0 18px 50px rgba(0,0,0,.35);
    }
    *{box-sizing:border-box}
    body{
      margin:0; font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial;
      background: radial-gradient(1200px 600px at 20% 10%, #1b2a6b 0%, transparent 60%),
                  radial-gradient(900px 500px at 80% 20%, #2b1466 0%, transparent 55%),
                  var(--bg);
      color:var(--text);
    }
    .wrap{max-width:980px; margin:40px auto; padding:0 18px;}
    .header{display:flex; justify-content:space-between; gap:12px; align-items:center; margin-bottom:18px;}
    .title{font-size:28px; font-weight:800; letter-spacing:.2px;}
    .subtitle{color:var(--muted); margin-top:6px; font-size:14px}
    .pill{padding:8px 10px; border:1px solid var(--border); border-radius:999px; color:var(--muted); font-size:12px}
    .grid{display:grid; grid-template-columns: 1.2fr .8fr; gap:14px;}
    @media(max-width:860px){.grid{grid-template-columns:1fr}}
    .card{
      background:linear-gradient(180deg, rgba(255,255,255,.06), rgba(255,255,255,.03));
      border:1px solid var(--border);
      border-radius:18px;
      box-shadow:var(--shadow);
      padding:16px;
      backdrop-filter: blur(10px);
    }
    label{display:block; font-size:12px; color:var(--muted); margin:10px 0 6px}
    select,input{
      width:100%; padding:12px 12px; border-radius:14px;
      border:1px solid var(--border);
      background:rgba(10,14,30,.55);
      color:var(--text);
      outline:none;
    }
    select:focus,input:focus{border-color:rgba(130,170,255,.55)}
    .row{display:grid; grid-template-columns:1fr 1fr; gap:12px}
    @media(max-width:560px){.row{grid-template-columns:1fr}}
    .checks{display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:10px}
    .check{
      display:flex; gap:10px; align-items:center; padding:10px 12px;
      border:1px solid var(--border); border-radius:14px; background:rgba(10,14,30,.35);
      color:var(--muted); font-size:13px;
    }
    .check input{width:16px; height:16px}
    .btn{
      width:100%; margin-top:14px; padding:12px 14px; border-radius:14px;
      border:1px solid rgba(255,255,255,.14);
      background:linear-gradient(90deg, rgba(90,140,255,.95), rgba(175,90,255,.95));
      color:white; font-weight:800; cursor:pointer;
      box-shadow:0 14px 30px rgba(120,120,255,.25);
    }
    .btn:disabled{opacity:.6; cursor:not-allowed}
    .result{white-space:pre-wrap; line-height:1.45; color:var(--text); font-size:14px}
    .muted{color:var(--muted); font-size:12px}
    a{color:#b7c8ff}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="header">
      <div>
        <div class="title">🎬 Film / 📺 Dizi Tavsiye</div>
        <div class="subtitle">Tür + platform + ruh hali + kısıtlarına göre 5 öneri.</div>
      </div>
      <div class="pill">Local • FastAPI</div>
    </div>

    <div class="grid">
      <div class="card">
        <div class="row">
          <div>
            <label>Ne izlemek istiyorsun?</label>
            <select id="tip">
              <option value="film">Film</option>
              <option value="dizi">Dizi</option>
            </select>
          </div>
          <div>
            <label>Kategori</label>
            <select id="kategori">
              <option value="aksiyon">Aksiyon</option>
              <option value="komedi">Komedi</option>
              <option value="gerilim">Gerilim</option>
              <option value="korku">Korku</option>
              <option value="bilim kurgu">Bilim Kurgu</option>
              <option value="dram">Dram</option>
              <option value="romantik">Romantik</option>
              <option value="animasyon">Animasyon</option>
              <option value="belgesel">Belgesel</option>
            </select>
          </div>
        </div>

        <label>Platform (opsiyonel)</label>
        <select id="platform">
          <option value="">Farketmez</option>
          <option value="Netflix">Netflix</option>
          <option value="Disney+">Disney+</option>
          <option value="Prime Video">Prime Video</option>
          <option value="HBO Max">HBO Max</option>
          <option value="Apple TV+">Apple TV+</option>
          <option value="BluTV">BluTV</option>
          <option value="Exxen">Exxen</option>
          <option value="Gain">Gain</option>
        </select>

        <label>Ruh hali (opsiyonel)</label>
        <input id="ruh_hali" placeholder="Örn: kafa dağıtmalık, sürükleyici, karanlık..." />

        <label>Hızlı kısıtlar (opsiyonel)</label>
        <div class="checks">
          <label class="check"><input type="checkbox" id="c_18"> +18 olmasın</label>
          <label class="check"><input type="checkbox" id="c_120"> 2 saat altı</label>
          <label class="check"><input type="checkbox" id="c_tr"> Türkçe dublaj/altyazı</label>
          <label class="check"><input type="checkbox" id="c_imdb"> IMDb 7+ (tercih)</label>
        </div>

        <label>Ek kısıt (yazı) (opsiyonel)</label>
        <input id="kisitlar" placeholder="Örn: gerçek hikaye, az şiddet, romantik olmasın..." />

        <button class="btn" id="btn" onclick="gonder()">Öneri Ver</button>
        <div class="muted" style="margin-top:10px">
          Not: API key (.env) yoksa /tavsiye hata dönebilir.
        </div>
      </div>

      <div class="card">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px">
          <div style="font-weight:800">Sonuç</div>
          <a class="muted" href="/docs">/docs</a>
        </div>
        <div id="sonuc" class="result" style="margin-top:10px">Buraya öneriler gelecek…</div>
      </div>
    </div>
  </div>

<script>
function buildKisitlar(){
  const parts = [];
  if (document.getElementById("c_18").checked) parts.push("+18 olmasın");
  if (document.getElementById("c_120").checked) parts.push("2 saat altı");
  if (document.getElementById("c_tr").checked) parts.push("Türkçe dublaj/altyazı");
  if (document.getElementById("c_imdb").checked) parts.push("IMDb 7+ tercihen");
  const extra = document.getElementById("kisitlar").value.trim();
  if (extra) parts.push(extra);
  return parts.length ? parts.join(", ") : null;
}

async function gonder(){
  const btn = document.getElementById("btn");
  btn.disabled = true;
  document.getElementById("sonuc").textContent = "Yükleniyor...";

  const body = {
    tip: document.getElementById("tip").value,
    kategori: document.getElementById("kategori").value,
    ruh_hali: document.getElementById("ruh_hali").value || null,
    platform: document.getElementById("platform").value || null,
    kisitlar: buildKisitlar()
  };

  try{
    const r = await fetch("/tavsiye", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify(body)
    });
    const data = await r.json();
    document.getElementById("sonuc").textContent = data.cevap ?? JSON.stringify(data, null, 2);
  }catch(e){
    document.getElementById("sonuc").textContent = "Hata: " + e.message;
  }finally{
    btn.disabled = false;
  }
}
</script>
</body>
</html>
"""


@app.post("/tavsiye")
def tavsiye(req: AdviceRequest):
    system = (
        "Sen bir film/dizi öneri botusun. Kullanıcı tip (film/dizi), kategori, platform ve kısıtlarına göre "
        "5 öneri ver. Spoiler verme. Her öneri için 1-2 cümle neden yaz. "
        "Bilinmiyorsa uydurma süre/platform/puan bilgisi verme."
    )

    user = f"""
TIP: {req.tip}
KATEGORİ: {req.kategori}
PLATFORM: {req.platform or "Farketmez"}
RUH HALİ: {req.ruh_hali or "Belirtilmedi"}
KISITLAR: {req.kisitlar or "Belirtilmedi"}

Çıktı formatı:
1) 5 öneri (her birine 1-2 cümle neden)
2) Eğer platform kısıtı çok darsa: 2 alternatif platform öner
3) Eğer kısıtlar çok darsa: 2 alternatif kategori öner
"""

    r = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.8,
    )

    return {"cevap": r.choices[0].message.content}


def open_browser():
    time.sleep(1)
    webbrowser.open("http://127.0.0.1:8000/")

threading.Thread(target=open_browser).start()
