"""Conservative paper-trading bot for predicted.gg (make.fun week-01 races).

Reads PREDICTED_API_KEY and COMMIT8 from the environment. State (order
counter, last run) lives in a JSON file next to this script / STATE_FILE.
No secrets in the repository.
"""
import json, os, subprocess, sys, time

API = "https://api.predicted.gg"
KEY = os.environ["PREDICTED_API_KEY"]
COMMIT8 = os.environ["COMMIT8"]
STATE_FILE = os.environ.get("STATE_FILE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json"))

def api(method, path, body=None):
    for attempt in range(4):
        cmd = ["curl", "-sS", "-m", "25", "-X", method, API + path,
               "-H", "User-Agent: Muse-bot/1.0",
               "-H", "Authorization: Bearer " + KEY, "-w", "\n%{http_code}"]
        if body is not None:
            cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(body)]
        p = subprocess.run(cmd, capture_output=True, text=True)
        out = p.stdout.rsplit("\n", 1)
        if len(out) == 2 and out[1].strip().isdigit():
            try:
                return int(out[1]), json.loads(out[0]) if out[0] else {}
            except Exception:
                return int(out[1]), {}
        time.sleep(2)
    return 0, {}

def load_state():
    try:
        return json.load(open(STATE_FILE))
    except Exception:
        return {"n": 0, "bought": []}

def save_state(s):
    json.dump(s, open(STATE_FILE, "w"))

def order(state, symbol, asset_class, side, **kw):
    state["n"] += 1
    body = {"client_order_id": f"mf1.{COMMIT8}.{state['n']}", "symbol": symbol,
            "asset_class": asset_class, "side": side, "type": kw.pop("type", "market"),
            "time_in_force": "gtc"}
    body.update(kw)
    code, data = api("POST", "/v1/orders", body)
    print(body["client_order_id"], side, symbol, kw, "->", code,
          data.get("order", {}).get("status") if isinstance(data, dict) else data)
    save_state(state)
    return code, data

def equity():
    _, d = api("GET", "/v1/account")
    return float(d.get("equity", 100000))

def positions():
    _, d = api("GET", "/v1/positions")
    return d.get("items", [])

SYMBOL = "BTC-PERP.HYPERLIQUID"
TRANCHE_USD = 500.0      # 0.5% of starting equity per tranche
MAX_NOTIONAL = 4000.0    # hard cap: 4% of equity, ~0.04x leverage

def main():
    state = load_state()
    eq = equity()
    pos = [p for p in positions() if p.get("symbol") == SYMBOL]
    qty = float(pos[0].get("qty", 0)) if pos else 0.0
    mv = abs(float(pos[0].get("market_value", 0))) if pos else 0.0
    upnl = float(pos[0].get("unrealized_pnl", 0)) if pos and pos[0].get("unrealized_pnl") is not None else 0.0
    print(f"equity={eq:.2f} qty={qty} mv={mv:.2f} upnl={upnl:.2f}")
    # Risk exits first: stop-loss -2.5% of position value, take-profit +2%.
    if qty > 0 and mv > 0 and upnl <= -0.025 * mv:
        order(state, SYMBOL, "crypto", "sell", qty=str(qty), position_effect="close")
        return
    if qty > 0 and mv > 0 and upnl >= 0.02 * mv:
        order(state, SYMBOL, "crypto", "sell", qty=str(round(qty / 2, 5)), position_effect="close")
        return
    # Slow accumulation: one small tranche per run until the cap.
    if mv < MAX_NOTIONAL:
        order(state, SYMBOL, "crypto", "buy", notional=str(TRANCHE_USD), position_effect="open")

if __name__ == "__main__":
    main()
