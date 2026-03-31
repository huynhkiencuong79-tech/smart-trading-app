from flask import Flask
import numpy as np
import pandas as pd
import yfinance as yf

app = Flask(__name__)

VN30 = ["MWG.VN","FPT.VN","VCB.VN","VHM.VN","HPG.VN","TCB.VN","MBB.VN","ACB.VN","VPB.VN","VIC.VN"]
ALL = VN30 + ["SSI.VN","VND.VN","DGC.VN","REE.VN","GAS.VN","PLX.VN"]

def analyze(stock):
    try:
        data = yf.download(stock, start="2022-01-01", progress=False)
        if data.empty:
            return None

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        data = data[['Close']].dropna()
        data['log_return'] = np.log(data['Close']/data['Close'].shift(1))
        data = data.dropna()

        S0 = data['Close'].iloc[-1]
        mu = data['log_return'].rolling(20).mean().iloc[-1]
        sigma = data['log_return'].rolling(20).std().iloc[-1]

        sims=[]
        for _ in range(2000):
            price=S0
            for _ in range(10):
                price*=np.exp(np.random.normal(mu,sigma))
            sims.append(price)

        sims = np.array(sims)

        prob_up = np.mean(sims >= S0*1.05)
        prob_down = np.mean(sims <= S0*0.95)

        score = prob_up - prob_down

        if score > 0.3:
            signal = "MUA"
        elif score > 0.1:
            signal = "CHỜ"
        else:
            signal = "TRÁNH"

        return {
            "stock":stock.replace(".VN",""),
            "price":round(S0,1),
            "prob_up":prob_up,
            "prob_down":prob_down,
            "score":score,
            "signal":signal
        }
    except:
        return None

@app.route("/")
def home():
    all_results = [analyze(s) for s in ALL]
    all_results = [r for r in all_results if r]
    all_results = sorted(all_results, key=lambda x:x["score"], reverse=True)

    vn30_results = [analyze(s) for s in VN30]
    vn30_results = [r for r in vn30_results if r]
    vn30_results = sorted(vn30_results, key=lambda x:x["score"], reverse=True)

    mwg = [r for r in all_results if r["stock"]=="MWG"][0]
    top_vn30 = [r for r in vn30_results if r["stock"]!="MWG"][:5]
    top_all = [r for r in all_results if r["stock"]!="MWG"][:1]

    html = "<html><body style='background:#121212;color:white;font-family:Arial;'>"
    html += "<h1>🔥 SMART TRADING DASHBOARD</h1>"

    html += "<h2>⭐ MWG CORE (70%)</h2>"
    html += f"<div>{mwg['stock']} | {mwg['price']} | ↑{round(mwg['prob_up']*100,1)}% ↓{round(mwg['prob_down']*100,1)}% | {mwg['signal']}</div>"

    html += "<h2>📊 VN30 (20%)</h2>"
    for r in top_vn30:
        html += f"<div>{r['stock']} | {r['price']} | ↑{round(r['prob_up']*100,1)}% ↓{round(r['prob_down']*100,1)}% | {r['signal']}</div>"

    html += "<h2>🔥 KÈO NGON NHẤT (10%)</h2>"
    for r in top_all:
        html += f"<div><b>{r['stock']}</b> | {r['price']} | ↑{round(r['prob_up']*100,1)}% ↓{round(r['prob_down']*100,1)}% | {r['signal']}</div>"

    best = top_all[0]
    html += f"<h2>📢 GỢI Ý: {best['stock']} ({best['signal']})</h2>"

    html += "</body></html>"
    return html

if __name__ == "__main__":
    app.run()
