"""
ETF 159325 实时数据分析脚本
使用akshare获取数据并生成分析报告
"""
import sys
import subprocess
from datetime import datetime, timedelta

def install_akshare():
    """安装akshare库"""
    try:
        import akshare
        print("✓ akshare已安装")
        return True
    except ImportError:
        print("正在安装akshare...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "akshare"])
        print("✓ akshare安装成功")
        return True

def analyze_etf():
    """主分析函数"""
    import akshare as ak
    import pandas as pd
    
    etf_code = "159325"
    print(f"\n{'='*60}")
    print(f"ETF {etf_code} 数据分析报告")
    print(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    # 1. 获取实时行情数据
    print("📊 获取实时行情数据...")
    try:
        spot_df = ak.fund_etf_spot_em()
        etf_spot = spot_df[spot_df['代码'] == etf_code]
        
        if not etf_spot.empty:
            row = etf_spot.iloc[0]
            print(f"\n【实时行情】")
            print(f"  名称: {row.get('名称', 'N/A')}")
            print(f"  最新价: {row.get('最新价', 'N/A')}")
            print(f"  涨跌幅: {row.get('涨跌幅', 'N/A')}%")
            print(f"  涨跌额: {row.get('涨跌额', 'N/A')}")
            print(f"  成交量: {row.get('成交量', 'N/A')}")
            print(f"  成交额: {row.get('成交额', 'N/A')}")
            print(f"  今开: {row.get('今开', 'N/A')}")
            print(f"  最高: {row.get('最高', 'N/A')}")
            print(f"  最低: {row.get('最低', 'N/A')}")
            print(f"  昨收: {row.get('昨收', 'N/A')}")
            
            current_price = float(row.get('最新价', 0))
            change_pct = float(row.get('涨跌幅', 0))
            volume = row.get('成交量', 'N/A')
            turnover = row.get('成交额', 'N/A')
        else:
            print("  ⚠ 未找到实时行情数据")
            current_price = change_pct = volume = turnover = None
    except Exception as e:
        print(f"  ✗ 获取实时行情失败: {e}")
        current_price = change_pct = volume = turnover = None
    
    # 2. 获取历史K线数据
    print("\n📈 获取历史K线数据...")
    try:
        hist_df = ak.fund_etf_hist_em(symbol=etf_code, period="daily", adjust="qfq")
        
        if not hist_df.empty and len(hist_df) > 0:
            print(f"\n【历史K线】(最近10个交易日)")
            recent = hist_df.tail(10)
            print(recent.to_string(index=False))
            
            # 计算近期趋势
            if len(hist_df) >= 5:
                last_5 = hist_df.tail(5)['收盘'].values
                first_5 = hist_df.tail(20).head(5)['收盘'].values if len(hist_df) >= 20 else hist_df.head(5)['收盘'].values
                
                avg_5 = last_5.mean()
                avg_20 = first_5.mean() if len(first_5) > 0 else avg_5
                
                trend = "↑ 上升" if avg_5 > avg_20 else "↓ 下降"
                print(f"\n【趋势分析】")
                print(f"  5日均价: {avg_5:.3f}")
                print(f"  近期均价: {avg_20:.3f}")
                print(f"  趋势: {trend}")
                
                # 计算涨跌幅
                if len(hist_df) >= 2:
                    last_close = hist_df.iloc[-1]['收盘']
                    prev_close = hist_df.iloc[-2]['收盘']
                    daily_change = ((last_close - prev_close) / prev_close) * 100
                    print(f"  日涨跌幅: {daily_change:.2f}%")
        else:
            print("  ⚠ 未找到历史K线数据")
    except Exception as e:
        print(f"  ✗ 获取历史K线失败: {e}")
    
    # 3. 获取ETF份额变动数据
    print("\n📋 获取ETF份额变动数据...")
    try:
        shares_df = ak.fund_etf_sh_etf_fund_flow_em(symbol=etf_code)
        
        if not shares_df.empty and len(shares_df) > 0:
            print(f"\n【份额变动】(最近10条)")
            print(shares_df.tail(10).to_string(index=False))
            
            # 分析份额变化趋势
            if len(shares_df) >= 2:
                latest_shares = float(shares_df.iloc[-1].iloc[1]) if len(shares_df.columns) > 1 else 0
                prev_shares = float(shares_df.iloc[-2].iloc[1]) if len(shares_df.columns) > 1 else 0
                
                if prev_shares > 0:
                    shares_change = ((latest_shares - prev_shares) / prev_shares) * 100
                    print(f"\n【份额变化】")
                    print(f"  最新份额: {latest_shares:,.0f}")
                    print(f"  上期份额: {prev_shares:,.0f}")
                    print(f"  份额变化: {shares_change:+.2f}%")
        else:
            print("  ⚠ 未找到份额变动数据")
    except Exception as e:
        print(f"  ✗ 获取份额变动失败: {e}")
    
    # 4. 生成总结报告
    print(f"\n{'='*60}")
    print(f"📝 分析总结")
    print(f"{'='*60}")
    
    print(f"\n【核心指标】")
    if current_price:
        print(f"  当前价格: ¥{current_price:.3f}")
        print(f"  涨跌幅: {change_pct:+.2f}%")
    
    if volume:
        print(f"  成交量: {volume}")
    if turnover:
        print(f"  成交额: {turnover}")
    
    print(f"\n【投资建议参考】")
    if current_price and change_pct:
        if change_pct > 2:
            print("  ⚠ 今日涨幅较大，注意追高风险")
        elif change_pct < -2:
            print("  ⚠ 今日跌幅较大，关注支撑位")
        elif abs(change_pct) < 0.5:
            print("  📌 价格波动较小，市场观望情绪浓厚")
        else:
            print("  📌 价格正常波动")
    
    print(f"\n  ⚠ 免责声明：以上数据仅供参考，不构成投资建议")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    if install_akshare():
        analyze_etf()
