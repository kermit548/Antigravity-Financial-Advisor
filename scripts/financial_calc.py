import argparse
import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def calculate_projection(
    savings: float,
    rate: float,
    duration: int,
    principal: float = 0.0,
    inflation_rate: float = 0.0,
) -> Tuple[float, List[Dict[str, float]]]:
    """計算複利成長明細（期初投入計息，確保 前期餘額 + 當期投入 + 當期利息 == 期末餘額）。"""
    r = rate / 100.0
    inf = inflation_rate / 100.0
    balance = float(principal)
    records: List[Dict[str, float]] = []

    for year in range(1, duration + 1):
        start_balance = balance
        invested_base = start_balance + savings
        interest = invested_base * r
        balance = invested_base + interest
        real_balance = balance / ((1.0 + inf) ** year) if inf > 0 else balance
        records.append(
            {
                "year": year,
                "start_balance": start_balance,
                "savings": float(savings),
                "interest": interest,
                "balance": balance,
                "real_balance": real_balance,
            }
        )

    return balance, records


def calculate_scenarios(
    savings: float,
    base_rate: float,
    duration: int,
    principal: float = 0.0,
    inflation_rate: float = 0.0,
    spread: float = 2.0,
) -> List[Dict[str, float]]:
    """計算悲觀、基準、樂觀三情境期末名目與實質資產及 4% 提領金流。"""
    cases = [
        ("悲觀情境 (保守防禦)", max(0.0, base_rate - spread)),
        ("基準情境 (核心預期)", base_rate),
        ("樂觀情境 (順風成長)", base_rate + spread),
    ]
    results = []
    for label, r in cases:
        final_bal, recs = calculate_projection(savings, r, duration, principal, inflation_rate)
        real_bal = recs[-1]["real_balance"] if recs else principal
        results.append(
            {
                "label": label,
                "rate": r,
                "nominal_balance": final_bal,
                "real_balance": real_bal,
                "annual_drawdown_nominal": final_bal * 0.04,
                "monthly_drawdown_nominal": (final_bal * 0.04) / 12.0,
                "monthly_drawdown_real": (real_bal * 0.04) / 12.0,
            }
        )
    return results


def calculate_margin_stress(
    collateral: float,
    loan: float,
    annual_rate: float = 2.5,
    target_ratio: float = 180.0,
    warn_ratio: float = 160.0,
    call_ratio: float = 130.0,
) -> Dict[str, object]:
    """計算股票/債券質押維持率壓力測試、追繳補倉現金與償還本金水位。"""
    if loan <= 0:
        return {
            "collateral": collateral,
            "loan": 0.0,
            "current_ratio": float("inf"),
            "annual_interest": 0.0,
            "stress_rows": [],
        }

    shocks = [0, -10, -15, -20, -25, -30, -35]
    rows = []
    for drop_pct in shocks:
        stressed_col = collateral * (1.0 + drop_pct / 100.0)
        ratio = (stressed_col / loan) * 100.0
        if ratio < call_ratio:
            status = "L3 追繳斷頭警報"
        elif ratio < warn_ratio:
            status = "L2 跌破警戒水位"
        elif ratio < target_ratio:
            status = "L1 低於目標防線"
        else:
            status = "安全緩衝區"

        # 補繳擔保品使維持率回到目標防線 target_ratio，或回到追繳線 call_ratio
        topup_to_call = max(0.0, (call_ratio / 100.0) * loan - stressed_col)
        topup_to_target = max(0.0, (target_ratio / 100.0) * loan - stressed_col)
        # 直接償還借款本金使剩餘借款維持率回到 target_ratio
        repay_to_target = max(0.0, loan - stressed_col / (target_ratio / 100.0))

        rows.append(
            {
                "shock_pct": drop_pct,
                "stressed_collateral": stressed_col,
                "maintenance_ratio": ratio,
                "status": status,
                "topup_to_call": topup_to_call,
                "topup_to_target": topup_to_target,
                "repay_loan_to_target": repay_to_target,
            }
        )

    return {
        "collateral": collateral,
        "loan": loan,
        "current_ratio": (collateral / loan) * 100.0,
        "annual_interest": loan * (annual_rate / 100.0),
        "target_ratio": target_ratio,
        "warn_ratio": warn_ratio,
        "call_ratio": call_ratio,
        "stress_rows": rows,
    }


def calculate_rebalance(
    asset_classes: List[Dict[str, object]],
    drift_threshold_pct: float = 5.0,
) -> Dict[str, object]:
    """計算資產配置權重偏離度與買賣再平衡金額（自動排除 exclude_from_ratio 項目）。"""
    included = [a for a in asset_classes if not a.get("exclude_from_ratio", False)]
    excluded = [a for a in asset_classes if a.get("exclude_from_ratio", False)]

    total_active = sum(float(a["current_value"]) for a in included)
    if total_active <= 0:
        raise ValueError("有效投資池總市值必須大於 0")

    target_sum = sum(float(a["target_pct"]) for a in included)
    if abs(target_sum - 100.0) > 0.05:
        raise ValueError(f"目標配置權重總和必須為 100%，目前為 {target_sum:.2f}%")

    rows = []
    for item in included:
        name = str(item["name"])
        cur_val = float(item["current_value"])
        tgt_pct = float(item["target_pct"])
        min_pct = float(item.get("min_pct", tgt_pct - drift_threshold_pct))
        max_pct = float(item.get("max_pct", tgt_pct + drift_threshold_pct))

        cur_pct = (cur_val / total_active) * 100.0
        drift_pct = cur_pct - tgt_pct
        target_val = total_active * (tgt_pct / 100.0)
        delta_val = target_val - cur_val

        out_of_band = (cur_pct < min_pct) or (cur_pct > max_pct) or (abs(drift_pct) >= drift_threshold_pct)
        if out_of_band:
            action = "建議減碼回收" if delta_val < 0 else "建議逢低回補"
        else:
            action = "維持現狀"

        rows.append(
            {
                "name": name,
                "current_value": cur_val,
                "current_pct": cur_pct,
                "target_pct": tgt_pct,
                "band_str": f"{min_pct:.1f}%~{max_pct:.1f}%",
                "drift_pct": drift_pct,
                "delta_value": delta_val,
                "triggered": out_of_band,
                "action": action,
            }
        )

    return {
        "total_active_value": total_active,
        "excluded_safety_cushion": sum(float(x["current_value"]) for x in excluded),
        "rows": rows,
    }


def create_report(
    client: str,
    target: float,
    duration: int,
    rate: float,
    savings: float,
    out_path: str,
    principal: float = 0.0,
    inflation: float = 0.0,
) -> None:
    final_balance, records = calculate_projection(savings, rate, duration, principal, inflation)
    scenarios = calculate_scenarios(savings, rate, duration, principal, inflation)

    annual_drawdown = final_balance * 0.04
    monthly_drawdown = annual_drawdown / 12.0
    final_real = records[-1]["real_balance"] if records else principal
    total_contributed = principal + savings * duration

    scenario_rows_html = ""
    for sc in scenarios:
        scenario_rows_html += f"""
                    <tr>
                        <td class="highlight">{sc['label']}</td>
                        <td class="text-center">{sc['rate']:.2f}%</td>
                        <td class="text-right highlight">NT$ {sc['nominal_balance']:,.0f}</td>
                        <td class="text-right">NT$ {sc['real_balance']:,.0f}</td>
                        <td class="text-right">NT$ {sc['monthly_drawdown_nominal']:,.0f} / 月</td>
                    </tr>"""

    real_col_header = '<th class="text-right">實質購買力餘額 (元)</th>' if inflation > 0 else ""

    html_content = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>全球資產配置與退休理財規劃建議書 - {client}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&family=Noto+Sans+TC:wght@300;400;700;900&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg: #0a0e27;
            --bg-card: rgba(17, 22, 58, 0.7);
            --ink: #eef3ff;
            --ink-secondary: #b8c5e0;
            --accent: #00d4ff;
            --accent-pink: #ff006e;
            --border: rgba(238, 243, 255, 0.15);
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background-color: var(--bg);
            color: var(--ink);
            font-family: 'Inter', 'Noto Sans TC', sans-serif;
            line-height: 1.6;
            padding: 40px 20px;
            background-image: radial-gradient(circle at 10% 20%, rgba(0, 212, 255, 0.1) 0%, transparent 40%),
                              radial-gradient(circle at 90% 80%, rgba(255, 0, 110, 0.08) 0%, transparent 40%);
            background-attachment: fixed;
        }}
        .container {{ max-width: 1000px; margin: 0 auto; }}
        header {{ text-align: center; margin-bottom: 50px; border-bottom: 1px solid var(--border); padding-bottom: 30px; }}
        h1 {{
            font-size: 32px; font-weight: 900; letter-spacing: 2px; color: #fff; margin-bottom: 15px;
            background: linear-gradient(135deg, #fff 0%, var(--ink-secondary) 50%, var(--accent) 100%);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }}
        .meta-info {{ font-size: 14px; color: var(--ink-secondary); font-weight: 300; }}
        .meta-info span {{ margin: 0 15px; color: var(--accent); }}
        section {{
            background: var(--bg-card); backdrop-filter: blur(10px); border: 1px solid var(--border);
            border-radius: 16px; padding: 35px; margin-bottom: 40px; box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        }}
        h2 {{ font-size: 21px; font-weight: 700; margin-bottom: 25px; color: var(--accent); border-left: 4px solid var(--accent-pink); padding-left: 12px; }}
        p {{ font-size: 16px; color: var(--ink-secondary); margin-bottom: 20px; font-weight: 300; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 15px; }}
        th {{ background-color: rgba(0, 212, 255, 0.1); color: var(--accent); font-weight: 600; text-align: left; padding: 14px 18px; border-bottom: 2px solid var(--accent); }}
        td {{ padding: 14px 18px; border-bottom: 1px solid var(--border); color: var(--ink-secondary); font-weight: 300; }}
        tr:hover td {{ color: #fff; background-color: rgba(238, 243, 255, 0.02); }}
        .text-right {{ text-align: right; }}
        .text-center {{ text-align: center; }}
        .highlight {{ color: #fff; font-weight: 600; }}
        .summary-card {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 20px; margin-top: 20px; }}
        .card-item {{ background: rgba(255, 255, 255, 0.03); border: 1px solid var(--border); border-radius: 12px; padding: 20px; }}
        .card-label {{ font-size: 14px; color: var(--ink-secondary); margin-bottom: 5px; }}
        .card-value {{ font-size: 24px; font-weight: 700; color: var(--accent); }}
        .card-desc {{ font-size: 13px; color: var(--ink-secondary); margin-top: 5px; }}
        ul {{ list-style-type: none; margin-left: 10px; }}
        li {{ margin-bottom: 12px; color: var(--ink-secondary); font-weight: 300; position: relative; padding-left: 20px; }}
        li::before {{ content: "▪"; color: var(--accent-pink); position: absolute; left: 0; top: 0; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>全球資產配置與退休理財規劃建議書</h1>
            <div class="meta-info">
                客戶：<strong>{client} 先生/女士</strong>
                <span>|</span>
                規劃日期：<strong>{datetime.now().strftime('%Y/%m/%d')}</strong>
            </div>
        </header>

        <section>
            <h2>一、 退休理財規劃摘要</h2>
            <p>本建議書模擬長期資產複利增值與永續提領金流。設定期初本金新台幣 {principal:,.0f} 元，規劃期間每年期初定期投入新台幣 {savings:,.0f} 元（累計總本金 {total_contributed:,.0f} 元），基準預期年化報酬率 {rate:.2f}%，通膨折現假設 {inflation:.2f}%，試算期程 {duration} 年。</p>
            <div class="summary-card">
                <div class="card-item">
                    <div class="card-label">期末名目累積總額</div>
                    <div class="card-value">NT$ {final_balance:,.0f} 元</div>
                    <div class="card-desc">退休目標達成率：{(final_balance / target * 100.0) if target > 0 else 100.0:.1f}%</div>
                </div>
                <div class="card-item">
                    <div class="card-label">期末實質購買力 (扣通膨)</div>
                    <div class="card-value">NT$ {final_real:,.0f} 元</div>
                    <div class="card-desc">按年通膨率 {inflation:.2f}% 折算現值</div>
                </div>
                <div class="card-item">
                    <div class="card-label">退休年領金流 (4% 法則)</div>
                    <div class="card-value">NT$ {annual_drawdown:,.0f} 元</div>
                    <div class="card-desc">折合每月約 NT$ {monthly_drawdown:,.0f} 元</div>
                </div>
            </div>
        </section>

        <section>
            <h2>二、 多重情境敏感度推演（推測情境）</h2>
            <p>為避免單一點位預期偏誤，以下列出悲觀、基準與樂觀三種報酬率假設下的期末資產與提領範圍：</p>
            <table>
                <thead>
                    <tr>
                        <th>推演情境</th>
                        <th class="text-center">年化報酬假設</th>
                        <th class="text-right">期末名目資產</th>
                        <th class="text-right">期末實質購買力</th>
                        <th class="text-right">4% 提領月金流</th>
                    </tr>
                </thead>
                <tbody>{scenario_rows_html}
                </tbody>
            </table>
        </section>

        <section>
            <h2>三、 全球化核心與衛星資產配置架構</h2>
            <p>基於分散風險與控制摩擦成本考量，建議採取以下三層核心與衛星配置原則：</p>
            <ul>
                <li><strong>核心全球被動配置 (50% ~ 60%)</strong>：以全球全市場低成本指數 ETF 為基石，搭配本國市值型部位，低成本參與長期經濟實質成長。</li>
                <li><strong>結構性產能與因子衛星 (20% ~ 30%)</strong>：聚焦具備實體產能壁壘與定價權之產業龍頭及低相關性價值/動能因子，獲取風險調整後超額報酬。</li>
                <li><strong>防禦型債息與流動性安全墊 (15% ~ 25%)</strong>：配置高評級投資等級債券與超短期公債/現金儲備，提供穩定息收與極端行情下的再平衡彈藥。</li>
            </ul>
        </section>

        <section>
            <h2>四、 複利資產增長明細表</h2>
            <table>
                <thead>
                    <tr>
                        <th class="text-center">年度</th>
                        <th class="text-right">每年投入 (元)</th>
                        <th class="text-right">當期利息收益 (元)</th>
                        <th class="text-right">累積資產餘額 (元)</th>
                        {real_col_header}
                    </tr>
                </thead>
                <tbody>
"""

    for r in records:
        if duration > 20 and (5 < r["year"] < duration - 4):
            if r["year"] == 6:
                extra_td = '<td class="text-right">...</td>' if inflation > 0 else ""
                html_content += f"""
                    <tr>
                        <td class="text-center highlight">...</td>
                        <td class="text-right">...</td>
                        <td class="text-right">...</td>
                        <td class="text-right">...</td>
                        {extra_td}
                    </tr>"""
            continue

        real_td = f'<td class="text-right">NT$ {r["real_balance"]:,.0f}</td>' if inflation > 0 else ""
        html_content += f"""
                    <tr>
                        <td class="text-center highlight">第 {r['year']} 年</td>
                        <td class="text-right">NT$ {r['savings']:,.0f}</td>
                        <td class="text-right">NT$ {r['interest']:,.0f}</td>
                        <td class="text-right highlight">NT$ {r['balance']:,.0f}</td>
                        {real_td}
                    </tr>"""

    html_content += """
                </tbody>
            </table>
        </section>
    </div>
</body>
</html>
"""

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"成功產出 HTML 理財建議書：{out_path}")


def print_margin_table(res: Dict[str, object]) -> None:
    print(f"### 質押維持率壓力測試（擔保品: NT$ {res['collateral']:,.0f} | 借款: NT$ {res['loan']:,.0f} | 年息成本: NT$ {res['annual_interest']:,.0f}）\n")
    print("| 市場情境 | 壓力後擔保市值 | 預估維持率 | 風險分級狀態 | 回補至追繳線 (130%) | 回補至防線 (180%) | 償還本金回 180% |")
    print("| :--- | ---: | ---: | :--- | ---: | ---: | ---: |")
    for r in res["stress_rows"]:
        label = "現況基準 (0%)" if r["shock_pct"] == 0 else f"下跌 {r['shock_pct']}%"
        print(
            f"| {label} | NT$ {r['stressed_collateral']:,.0f} | {r['maintenance_ratio']:.2f}% | {r['status']} "
            f"| NT$ {r['topup_to_call']:,.0f} | NT$ {r['topup_to_target']:,.0f} | NT$ {r['repay_loan_to_target']:,.0f} |"
        )


def print_rebalance_table(res: Dict[str, object]) -> None:
    print(
        f"### 投資組合再平衡偏離檢測（有效投資池總計: NT$ {res['total_active_value']:,.0f} "
        f"| 已隔離隱性安全墊: NT$ {res['excluded_safety_cushion']:,.0f}）\n"
    )
    print("| 資產類別 | 現況市值 | 現況佔比 | 目標中位 (區間) | 偏離度 | 觸發狀態 | 建議調整金額 |")
    print("| :--- | ---: | ---: | :---: | ---: | :--- | ---: |")
    for r in res["rows"]:
        sign = "+" if r["drift_pct"] >= 0 else ""
        d_sign = "+" if r["delta_value"] >= 0 else ""
        flag = "L2 觸發再平衡" if r["triggered"] else "L1 區間內正常"
        print(
            f"| {r['name']} | NT$ {r['current_value']:,.0f} | {r['current_pct']:.2f}% "
            f"| {r['target_pct']:.1f}% ({r['band_str']}) | {sign}{r['drift_pct']:.2f}% | {flag} ({r['action']}) "
            f"| {d_sign}NT$ {r['delta_value']:,.0f} |"
        )


def run_concierge_check(profile_path: str) -> None:
    if not os.path.exists(profile_path):
        raise FileNotFoundError(f"找不到客戶狀態檔：{profile_path}")
    with open(profile_path, "r", encoding="utf-8") as f:
        profile = json.load(f)

    last_updated = profile.get("last_updated", "")
    days_stale = -1
    if last_updated:
        try:
            dt = datetime.strptime(last_updated, "%Y-%m-%d")
            days_stale = (datetime.now() - dt).days
        except ValueError:
            days_stale = -1

    print(f"## 尊榮管家主動預警巡檢報告（基準日：{last_updated}，距今 {days_stale} 天）\n")
    if days_stale > 30:
        print(f"- [L2 狀態時效提醒] 客戶持倉基準已超過 30 天未更新（距今 {days_stale} 天），請向客戶確認近期是否有增減碼。\n")

    pledge = profile.get("pledge_summary", {})
    if pledge:
        m_res = calculate_margin_stress(
            collateral=float(pledge.get("total_collateral_ntd", 0)),
            loan=float(pledge.get("total_loan_ntd", 0)),
            annual_rate=float(pledge.get("weighted_rate_pct", 2.5)),
            target_ratio=float(pledge.get("target_ratio_pct", 180.0)),
            warn_ratio=float(pledge.get("warn_ratio_pct", 160.0)),
            call_ratio=float(pledge.get("call_ratio_pct", 130.0)),
        )
        print_margin_table(m_res)
        print()

    allocs = profile.get("asset_classes", [])
    if allocs:
        r_res = calculate_rebalance(allocs, float(profile.get("rebalance_drift_threshold_pct", 5.0)))
        print_rebalance_table(r_res)
        print()

    watches = profile.get("special_monitors", [])
    if watches:
        print("### 結構型商品與戰術沙盒鎖定監控清單\n")
        print("| 標的 / 商品名稱 | 部位市值 | 監控規則與處置邊界 |")
        print("| :--- | ---: | :--- |")
        for w in watches:
            print(f"| {w['name']} | NT$ {float(w['value_ntd']):,.0f} | {w['rule']} |")


def run_self_test() -> None:
    # 1. 測試複利帳面恆等式（首年 300,000，報酬率 6%，利息應為 18,000，期末 318,000）
    bal, recs = calculate_projection(savings=300000, rate=6.0, duration=10, principal=1000000, inflation_rate=2.0)
    assert abs(recs[0]["interest"] - 78000.0) < 1e-6, f"首年利息計算錯誤: {recs[0]['interest']}"
    prev = 1000000.0
    for r in recs:
        assert abs((prev + r["savings"] + r["interest"]) - r["balance"]) < 1e-6, "複利逐年恆等式不平衡"
        assert r["real_balance"] < r["balance"], "正通膨下實質購買力應小於名目餘額"
        prev = r["balance"]
    assert abs(bal - recs[-1]["balance"]) < 1e-6

    # 2. 測試三情境單調遞增性
    scs = calculate_scenarios(savings=300000, base_rate=6.0, duration=20, principal=500000, inflation_rate=2.0)
    assert scs[0]["nominal_balance"] < scs[1]["nominal_balance"] < scs[2]["nominal_balance"]

    # 3. 測試質押維持率與追繳回補算術
    m = calculate_margin_stress(collateral=10000000, loan=5000000, annual_rate=2.5, target_ratio=180.0, warn_ratio=160.0, call_ratio=130.0)
    assert abs(m["current_ratio"] - 200.0) < 1e-6
    row_35 = [x for x in m["stress_rows"] if x["shock_pct"] == -35][0]
    # 10M * 0.65 = 6.5M, 6.5M / 5M = 130.0%
    assert abs(row_35["maintenance_ratio"] - 130.0) < 1e-6
    assert abs(row_35["topup_to_target"] - (5000000 * 1.80 - 6500000)) < 1e-6

    # 4. 測試再平衡加總恆等於零且成功隔離隱性安全墊
    sample_assets = [
        {"name": "核心股票", "current_value": 6000000, "target_pct": 50.0, "min_pct": 45.0, "max_pct": 55.0},
        {"name": "防禦債券", "current_value": 4000000, "target_pct": 50.0, "min_pct": 45.0, "max_pct": 55.0},
        {"name": "美元定存安全墊", "current_value": 15000000, "target_pct": 0.0, "exclude_from_ratio": True},
    ]
    reb = calculate_rebalance(sample_assets, drift_threshold_pct=5.0)
    assert abs(reb["total_active_value"] - 10000000.0) < 1e-6
    assert abs(reb["excluded_safety_cushion"] - 15000000.0) < 1e-6
    assert abs(sum(r["delta_value"] for r in reb["rows"])) < 1e-6
    assert reb["rows"][0]["triggered"] is True and abs(reb["rows"][0]["delta_value"] - (-1000000.0)) < 1e-6

    print("PASS: financial_calc.py 全部 4 組量化算術恆等式與邊界沙盒驗證通過。")


def main() -> None:
    parser = argparse.ArgumentParser(description="財經小智精準量化算力與建議書產檔引擎")
    parser.add_argument("--self-test", action="store_true", help="執行內建數學恆等式沙盒自檢")
    parser.add_argument(
        "--mode",
        choices=["report", "scenarios", "margin", "rebalance", "concierge"],
        default="report",
        help="運算模式：report(建議書) / scenarios(三情境推演) / margin(質押壓力測試) / rebalance(再平衡試算) / concierge(尊榮管家全檢)",
    )
    parser.add_argument("--client", default="貴賓客戶", help="客戶姓名")
    parser.add_argument("--principal", type=float, default=0.0, help="期初既有本金")
    parser.add_argument("--target", type=float, default=10000000.0, help="退休目標資產金額")
    parser.add_argument("--duration", type=int, default=20, help="規劃期程(年)")
    parser.add_argument("--rate", type=float, default=6.0, help="預期年化報酬率或質押利率(%%)")
    parser.add_argument("--inflation", type=float, default=0.0, help="預期年通膨率(%%)")
    parser.add_argument("--savings", type=float, default=300000.0, help="每年固定儲蓄金額")
    parser.add_argument("--collateral", type=float, default=0.0, help="質押擔保品總市值")
    parser.add_argument("--loan", type=float, default=0.0, help="質押借款總金額")
    parser.add_argument("--drift", type=float, default=5.0, help="再平衡偏離閾值(%%)")
    parser.add_argument("--profile", default="output/client_profile.json", help="私密客戶狀態檔路徑")
    parser.add_argument("--out", default="", help="輸出 HTML 檔案路徑（report 模式必填）")

    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    if args.mode == "concierge":
        run_concierge_check(args.profile)
        return

    if args.mode == "margin":
        col, ln, rt = args.collateral, args.loan, args.rate
        if col <= 0 and os.path.exists(args.profile):
            with open(args.profile, "r", encoding="utf-8") as f:
                p = json.load(f).get("pledge_summary", {})
                col = float(p.get("total_collateral_ntd", 0))
                ln = float(p.get("total_loan_ntd", 0))
                rt = float(p.get("weighted_rate_pct", 2.5))
        res = calculate_margin_stress(col, ln, rt)
        print_margin_table(res)
        return

    if args.mode == "rebalance":
        with open(args.profile, "r", encoding="utf-8") as f:
            profile = json.load(f)
        res = calculate_rebalance(profile.get("asset_classes", []), args.drift)
        print_rebalance_table(res)
        return

    if args.mode == "scenarios":
        scs = calculate_scenarios(args.savings, args.rate, args.duration, args.principal, args.inflation)
        print(f"### 三情境複利與實質購買力敏感度分析（期初本金: NT$ {args.principal:,.0f} | 年存: NT$ {args.savings:,.0f} | 期程: {args.duration} 年 | 通膨: {args.inflation:.1f}%）\n")
        print("| 情境類別 | 報酬率假設 | 期末名目總額 | 期末實質購買力 | 4% 名目月金流 | 4% 實質月金流 |")
        print("| :--- | ---: | ---: | ---: | ---: | ---: |")
        for s in scs:
            print(
                f"| {s['label']} | {s['rate']:.2f}% | NT$ {s['nominal_balance']:,.0f} | NT$ {s['real_balance']:,.0f} "
                f"| NT$ {s['monthly_drawdown_nominal']:,.0f} | NT$ {s['monthly_drawdown_real']:,.0f} |"
            )
        if args.out:
            create_report(args.client, args.target, args.duration, args.rate, args.savings, args.out, args.principal, args.inflation)
        return

    if not args.out:
        parser.error("在 report 模式下必須指定 --out 輸出檔案路徑")
    create_report(
        client=args.client,
        target=args.target,
        duration=args.duration,
        rate=args.rate,
        savings=args.savings,
        out_path=args.out,
        principal=args.principal,
        inflation=args.inflation,
    )


if __name__ == "__main__":
    main()
