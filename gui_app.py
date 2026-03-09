import tkinter as tk
import yfinance as yf

# 建立一個全域變數，用來當作儲存多檔股票的「購物車」
my_portfolio = []


# ==========================================
# 1. 功能引擎：加入清單
# ==========================================
def add_to_portfolio():
    symbol = entry_symbol.get().upper()
    price_str = entry_price.get()
    shares_str = entry_shares.get()

    if symbol == "" or price_str == "" or shares_str == "":
        update_result("⚠️ 請完整輸入代號、單價與股數！")
        return

    try:
        buy_price = float(price_str)
        shares = int(shares_str)
    except ValueError:
        update_result("⚠️ 格式錯誤：單價與股數必須是數字！")
        return

    # 把股票存進籃子裡
    my_portfolio.append({
        "symbol": symbol,
        "buy_price": buy_price,
        "shares": shares
    })

    # 在畫面上的清單框顯示出來
    listbox_portfolio.insert(tk.END, f"📌 {symbol} | 成本: {buy_price} | 股數: {shares}")

    # 清空輸入框，方便輸入下一檔
    entry_symbol.delete(0, tk.END)
    entry_price.delete(0, tk.END)
    entry_shares.delete(0, tk.END)
    update_result(f"✅ 已將 {symbol} 加入待查清單！")


# ==========================================
# 2. 功能引擎：開始結算
# ==========================================
def calculate_all():
    if len(my_portfolio) == 0:
        update_result("⚠️ 清單是空的，請先加入股票！")
        return

    update_result("🔍 連線抓取最新股價與 USD/TWD 匯率中，請稍候...\n")
    window.update()

    # 抓取最新匯率
    try:
        fx_hist = yf.Ticker("TWD=X").history(period="1d")
        usd_twd_rate = fx_hist['Close'].iloc[-1]
    except (KeyError, IndexError):
        usd_twd_rate = 32.0  # 備用匯率

    us_cost = 0
    us_profit = 0
    tw_cost = 0
    tw_profit = 0

    # 準備報表文字
    report = f"💵 系統採用 USD/TWD 匯率：{usd_twd_rate:.2f}\n"
    report += "-" * 40 + "\n"

    # 掃描購物車裡的所有股票
    for stock in my_portfolio:
        symbol = stock['symbol']
        buy_price = stock['buy_price']
        shares = stock['shares']

        try:
            hist = yf.Ticker(symbol).history(period="1d")
            if hist.empty:
                raise KeyError
            current_price = hist['Close'].iloc[-1]

            cost = buy_price * shares
            profit = (current_price - buy_price) * shares
            roi = (profit / cost) * 100

            # 客製化停損警告
            warning = ""
            if roi <= -10:
                warning = " 🚨(已達10%停損，請確認是否估值過高)"

            if symbol.endswith(".TW") or symbol.endswith(".TWO"):
                tw_cost += cost
                tw_profit += profit
                report += f"🇹🇼 {symbol} | 現價: {current_price:.2f} | 損益: {profit:.2f} {warning}\n"
            else:
                us_cost += cost
                us_profit += profit
                report += f"🇺🇸 {symbol} | 現價: {current_price:.2f} | 損益: {profit:.2f} {warning}\n"

        except (KeyError, IndexError):
            report += f"⚠️ 找不到 {symbol} 的資料\n"

    # 撰寫分類與總結算報表
    report += "\n" + "=" * 40 + "\n📊 【市場獨立結算】\n"

    if us_cost > 0:
        us_roi = (us_profit / us_cost) * 100
        report += f"🇺🇸 美股總成本 (USD): {us_cost:.2f}\n"
        report += f"🇺🇸 美股總損益 (USD): {us_profit:.2f} (報酬率: {us_roi:.2f}%)\n\n"

    if tw_cost > 0:
        tw_roi = (tw_profit / tw_cost) * 100
        report += f"🇹🇼 台股總成本 (TWD): {tw_cost:.2f}\n"
        report += f"🇹🇼 台股總損益 (TWD): {tw_profit:.2f} (報酬率: {tw_roi:.2f}%)\n\n"

    report += "=" * 40 + "\n🌍 【全球資產總結算 (換算為 TWD)】\n"
    total_cost_twd = tw_cost + (us_cost * usd_twd_rate)
    total_profit_twd = tw_profit + (us_profit * usd_twd_rate)

    if total_cost_twd > 0:
        total_roi = (total_profit_twd / total_cost_twd) * 100
        report += f"💰 總投入成本： {total_cost_twd:.2f} TWD\n"
        report += f"📈 總綜合損益： {total_profit_twd:.2f} TWD\n"
        report += f"🎯 綜合報酬率： {total_roi:.2f} %\n"

    update_result(report)


# ==========================================
# 3. 小幫手：更新文字顯示區
# ==========================================
def update_result(message):
    # tk.NORMAL 允許編輯，tk.DISABLED 禁止編輯 (防呆)
    text_result.config(state=tk.NORMAL)
    text_result.delete(1.0, tk.END)  # 清空原本的字
    text_result.insert(tk.END, message)  # 貼上新的字
    text_result.config(state=tk.DISABLED)


# ==========================================
# 4. 建立主視窗與排版 (外殼)
# ==========================================
window = tk.Tk()
window.title("💰 投資組合圖形化管理系統")
window.geometry("550x700")

# --- 輸入區 ---
frame_input = tk.Frame(window)
frame_input.pack(pady=10)

tk.Label(frame_input, text="代號:", font=("Arial", 10)).grid(row=0, column=0, padx=5)
entry_symbol = tk.Entry(frame_input, width=10, font=("Arial", 12))
entry_symbol.grid(row=0, column=1)

tk.Label(frame_input, text="單價:", font=("Arial", 10)).grid(row=0, column=2, padx=5)
entry_price = tk.Entry(frame_input, width=8, font=("Arial", 12))
entry_price.grid(row=0, column=3)

tk.Label(frame_input, text="股數:", font=("Arial", 10)).grid(row=0, column=4, padx=5)
entry_shares = tk.Entry(frame_input, width=8, font=("Arial", 12))
entry_shares.grid(row=0, column=5)

btn_add = tk.Button(frame_input, text="➕ 加入清單", command=add_to_portfolio, bg="lightgreen")
btn_add.grid(row=0, column=6, padx=10)

# --- 待查清單顯示區 (Listbox) ---
tk.Label(window, text="📋 目前持股清單:", font=("Arial", 12, "bold")).pack()
listbox_portfolio = tk.Listbox(window, width=50, height=5, font=("Arial", 10))
listbox_portfolio.pack(pady=5)

# --- 結算按鈕 ---
btn_calculate = tk.Button(window, text="🚀 開始連線結算", font=("Arial", 12, "bold"), command=calculate_all,
                          bg="lightblue")
btn_calculate.pack(pady=10)

# --- 最終報表顯示區 (Text) ---
# 使用 Text 元件來容納多行長篇報表
text_result = tk.Text(window, width=60, height=18, font=("Courier", 10), state=tk.DISABLED, bg="#f4f4f4")
text_result.pack(pady=10)

window.mainloop()
