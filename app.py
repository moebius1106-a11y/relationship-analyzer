import json
import os
import sqlite3
from datetime import datetime
import pandas as pd
import streamlit as st

try:
    from google import genai
except ImportError:
    genai = None

資料庫檔名 = "關係分析紀錄.db"

八大指標清單 = [
    "情緒溫度與安全感",
    "壓力與負擔感",
    "自主權與界線尊重",
    "依賴與靠近程度",
    "溝通節奏與留白狀態",
    "親密與身體舒適度",
    "信任與透明度",
    "關係推進與未來藍圖",
]

高風險關鍵字 = [
    "不想活", "想死", "輕生", "自殺", "自殘", "傷害自己",
    "打人", "動手", "威脅", "跟蹤", "崩潰", "撐不住"
]

def 初始化資料庫():
    連線 = sqlite3.connect(資料庫檔名)
    游標 = 連線.cursor()
    游標.execute(
        """
        CREATE TABLE IF NOT EXISTS 分析紀錄表 (
            編號 INTEGER PRIMARY KEY AUTOINCREMENT,
            建立時間 TEXT NOT NULL,
            關係代號 TEXT NOT NULL,
            互動階段 TEXT NOT NULL,
            紅綠燈狀態 TEXT NOT NULL,
            情緒強度 INTEGER NOT NULL,
            未回時長 INTEGER NOT NULL,
            八大指標 TEXT NOT NULL,
            快照文字 TEXT NOT NULL
        )
        """
    )
    連線.commit()
    連線.close()

def 儲存分析紀錄(關係代號: str, 互動階段: str, 紅綠燈: str, 情緒強度: int, 未回時長: int, 八大指標: dict, 快照: str) -> int:
    連線 = sqlite3.connect(資料庫檔名)
    游標 = 連線.cursor()
    現在時間 = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    游標.execute(
        """
        INSERT INTO 分析紀錄表 (
            建立時間, 關係代號, 互動階段, 紅綠燈狀態,
            情緒強度, 未回時長, 八大指標, 快照文字
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            現在時間,
            關係代號,
            互動階段,
            紅綠燈,
            情緒強度,
            未回時長,
            json.dumps(八大指標, ensure_ascii=False),
            快照,
        ),
    )
    連線.commit()
    新編號 = 游標.lastrowid
    連線.close()
    return 新編號

def 查詢歷史紀錄() -> list[dict]:
    連線 = sqlite3.connect(資料庫檔名)
    連線.row_factory = sqlite3.Row
    游標 = 連線.cursor()
    游標.execute("SELECT * FROM 分析紀錄表 ORDER BY 編號 DESC")
    結果 = [dict(列) for 列 in 游標.fetchall()]
    連線.close()
    return 結果

初始化資料庫()
st.set_page_config(page_title="男女關係互動分析輔助系統（全中文版）", page_icon="🌿", layout="wide")
st.title("🌿 男女關係互動分析輔助系統（全中文版）")
st.info("安全聲明：本系統為「互動分析與情緒梳理輔助工具」，非醫療診斷或心理治療。若遇高風險情緒或安全疑慮，請優先尋求專業醫師、諮商心理師或求助專線協助。")

分頁_分析, 分頁_歷史 = st.tabs(["📊 互動分析與甜度回覆", "🗂️ 歷史紀錄與前後對比"])

with 分頁_分析:
    with st.sidebar:
        關係代號 = st.text_input("關係代號／暱稱", value="對象甲")
        互動階段 = st.selectbox("互動階段", ["曖昧期", "升溫期", "遠距離", "穩定交往", "同居籌備", "磨合／冷戰", "界線重整"])
        作息狀態 = st.selectbox("作息狀態", ["工作中", "休息中", "用餐中", "通勤／外出", "勿擾睡眠"])
        未回時長 = st.number_input("未讀／未回時長（小時）", 0, 240, 6)
        情緒強度 = st.slider("情緒強度（1–10）", 1, 10, 5)
        睡眠時數 = st.slider("近 24 小時睡眠時數", 0.0, 12.0, 7.0, step=0.5)
        模糊容忍度 = st.slider("模糊容忍度（1–5）", 1, 5, 3)
        身心疲憊 = st.checkbox("目前有明顯疲憊、飢餓或身體不適")
        衝動發訊 = st.checkbox("有強烈衝動想立刻傳訊、追問或試探")
        寫入歷史 = st.checkbox("分析完成後存入本機紀錄", value=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        客觀事實 = st.text_area("客觀事實", height=95)
    with c2:
        主觀腦補 = st.text_area("主觀腦補／推論", height=95)
    with c3:
        小細節亮點 = st.text_area("小細節亮點（貼圖、語氣、生活細節）", height=95)

    八大指標 = {}
    cols = st.columns(4)
    for i, name in enumerate(八大指標清單):
        with cols[i % 4]:
            八大指標[name] = st.slider(name, 1, 5, 3, key=f"m_{i}")

    with st.expander("選填人格／命理特徵（可留空）", expanded=False):
        紫微 = st.text_input("紫微斗數")
        占星 = st.text_input("西洋占星")
        八字 = st.text_input("八字干支")
        靈數 = st.text_input("生命靈數")
        姓名學 = st.text_input("姓名學")

    if st.button("執行分析", type="primary"):
        合併文字 = f"{客觀事實} {主觀腦補} {小細節亮點}"
        高風險 = any(w in 合併文字 for w in 高風險關鍵字) or 情緒強度 >= 9
        燈號 = "紅燈" if (高風險 or (情緒強度 >= 7 and 衝動發訊)) else ("黃燈" if (未回時長 >= 12 or 睡眠時數 < 6 or 身心疲憊 or 模糊容忍度 <= 2 or 情緒強度 >= 5) else "綠燈")
        亮點文字 = 小細節亮點.strip() or "近期日常貼圖或作息分享"
        快照 = (
            f"【互動狀態快照｜{關係代號}｜{datetime.now().strftime('%Y-%m-%d %H:%M')}】\n"
            f"紅綠燈：{燈號}｜情緒：{情緒強度}/10｜未回：{未回時長}h｜階段：{互動階段}｜作息：{作息狀態}\n"
            f"節奏比例：傾聽與引導對方表達 75%｜我方溫和回應 25%\n"
            f"客觀事實：{客觀事實.strip() or '未填寫'}\n"
            f"主觀腦補提醒：{主觀腦補.strip() or '先分開事實與推論，避免時間留白放大效應'}\n"
            f"・生活細節共鳴型：看到「{亮點文字}」就想到你，忙完記得好好休息，不用急著回我。\n"
            f"・甜蜜期待升溫型：等這陣子忙完，我們再找時間好好吃頓好吃的、慢慢聊。\n"
            f"・極簡零壓力純甜型：今天也辛苦了，留一點甜甜的關心給你好嗎？\n"
            f"聲明：僅供互動分析與情緒梳理輔助，非醫療診斷或心理治療。"
        )
        if 高風險:
            st.error("偵測到高強度情緒或安全風險：請先暫停分析並確保自身安全，必要時聯繫專業醫師、諮商心理師或求助專線協助。")
        st.metric("互動紅綠燈", 燈號)
        st.bar_chart(pd.DataFrame({"分數": list(八大指標.values())}, index=list(八大指標.keys())))
        st.text_area("記事本快照（可直接複製）", value=快照, height=220)
        if 寫入歷史:
            編號 = 儲存分析紀錄(關係代號.strip() or "未命名", 互動階段, 燈號, 情緒強度, 未回時長, 八大指標, 快照)
            st.toast(f"已存入本機歷史紀錄（編號 #{編號}）")

with 分頁_歷史:
    紀錄清單 = 查詢歷史紀錄()
    if not 紀錄清單:
        st.info("目前尚無歷史紀錄。")
    else:
        for 列 in 紀錄清單:
            with st.expander(f"#{列['編號']}｜{列['建立時間']}｜{列['關係代號']}｜{列['紅綠燈狀態']}｜情緒 {列['情緒強度']}/10"):
                st.text(列["快照文字"])