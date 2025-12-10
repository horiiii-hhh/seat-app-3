import json
import random
import streamlit as st
from streamlit_autorefresh import st_autorefresh

# ======================
# 基本設定
# ======================
st.set_page_config(page_title="忘年会 席決め & 回収管理（完成版）", layout="wide")
st_autorefresh(interval=2000, key="refresh")

# ======================
# CSS（席ボタン大・光アニメ・机の板）
# ======================
st.markdown("""
<style>
.big-seat button {
    font-size: 22px !important;
    padding: 16px !important;
    height: 95px !important;
    width: 100% !important;
    border-radius: 14px !important;
}

.flash {
    animation: flashAnim 0.35s ease-out;
}
@keyframes flashAnim {
    0%   { box-shadow: 0 0 18px 8px yellow; }
    100% { box-shadow: none; }
}

.table-board {
    background: linear-gradient(180deg, #d2b48c, #c19a6b);
    border: 3px solid #8b5a2b;
    height: 32px;
    width: 100%;
    border-radius: 6px;
    margin: 12px 0 15px 0;
    box-shadow: 0 3px 5px rgba(0,0,0,0.25);
}
</style>
""", unsafe_allow_html=True)

# ======================
# メンバー一覧
# ======================
INITIAL_NAMES = [
    "ほり","やまと","ふうか","山崎","小野塚","そら",
    "あいら","まり","るみ","なお","しらい","たなか"
]

GENDER_OPTIONS = ["未設定","男","女"]
TAG_OPTIONS = ["未設定","明るい","普通","静かめ","よく飲む","あまり飲まない"]

# ======================
# 席ID → 日本語ラベル
# ======================
SEAT_LABEL_MAP = {
    "T1-U1": "机1 左奥",
    "T1-U2": "机1 中央上",
    "T1-U3": "机1 右奥",
    "T1-S1": "机1 左手前",
    "T1-S2": "机1 中央下",
    "T1-S3": "机1 右手前",

    "T2-U1": "机2 左奥",
    "T2-U2": "机2 中央上",
    "T2-U3": "机2 右奥",
    "T2-S1": "机2 左手前",
    "T2-S2": "机2 中央下",
    "T2-S3": "机2 右手前",
}

SEAT_IDS = list(SEAT_LABEL_MAP.keys())

# ======================
# 全体状態
# ======================
@st.cache_resource
def get_state():
    members = {
        n: {"gender":"未設定","tag":"未設定","paid":False}
        for n in INITIAL_NAMES
    }
    seats = {sid:"" for sid in SEAT_IDS}
    notes = {sid:"" for sid in SEAT_IDS}
    return {"members":members, "seats":seats, "notes":notes}

state = get_state()
members = state["members"]
seats = state["seats"]
notes = state["notes"]

# 光アニメ状態
if "flash" not in st.session_state:
    st.session_state.flash = {sid: False for sid in SEAT_IDS}

# ======================
# 関数
# ======================
def assign(member, sid):
    for k in seats:
        if seats[k] == member:
            seats[k] = ""
    seats[sid] = member

def clear_seats():
    for sid in seats:
        seats[sid] = ""

def balanced_shuffle():
    names = list(members.keys())
    random.shuffle(names)

    men = [n for n in names if members[n]["gender"]=="男"]
    women = [n for n in names if members[n]["gender"]=="女"]
    other = [n for n in names if members[n]["gender"] not in ("男","女")]

    result = []
    for a,b in zip(men,women):
        result.append(a)
        result.append(b)

    longer = men if len(men)>len(women) else women
    result += longer[len(result)//2:]
    result += other

    clear_seats()
    for sid,name in zip(SEAT_IDS, result):
        seats[sid] = name

def export_json():
    return json.dumps(
        {"members":members,"seats":seats,"notes":notes},
        ensure_ascii=False, indent=2
    )

def import_json(t):
    data = json.loads(t)
    for k,v in data["members"].items():
        members[k] = v
    for sid in seats:
        seats[sid] = data["seats"].get(sid,"")
        notes[sid] = data["notes"].get(sid,"")


# ======================
# UI
# ======================
st.title("忘年会 席決め & 会費回収（完成版）✨")

# ---- 保存/読み込み ----
with st.expander("保存・読み込み"):
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("JSONで保存", export_json(), file_name="seat.json", mime="application/json")

    with c2:
        up = st.file_uploader("JSONファイルを読み込み", type="json")
        if up:
            import_json(up.read().decode("utf-8"))
            st.success("読み込み完了！")


# ---- 2カラム ----
left, right = st.columns([1.3, 2])

# ======================
# 左：メンバー管理
# ======================
with left:
    st.header("メンバー管理")

    for name in members:
        info = members[name]
        c1,c2,c3,c4 = st.columns([1.3,1,1.2,0.8])

        with c1: st.write(f"**{name}**")

        with c2:
            info["gender"] = st.selectbox("性別", GENDER_OPTIONS,
                                          index=GENDER_OPTIONS.index(info["gender"]),
                                          key=f"gender_{name}")

        with c3:
            info["tag"] = st.selectbox("タグ", TAG_OPTIONS,
                                       index=TAG_OPTIONS.index(info["tag"]),
                                       key=f"tag_{name}")

        with c4:
            label = "💰" if info["paid"] else "〇"
            if st.button(label, key=f"paid_{name}"):
                info["paid"] = not info["paid"]

    st.write(f"回収済み：{sum(1 for m in members.values() if m['paid'])}人")


# ======================
# 右：席UI
# ======================
with right:
    st.header("席配置")

    selected = st.selectbox(
        "席に配置するメンバー",
        ["（選択なし）"] + list(members.keys())
    )

    a,b = st.columns(2)
    with a:
        if st.button("男女バランスランダム"):
            balanced_shuffle()
            st.success("ランダム配置OK！")

    with b:
        if st.button("全席クリア"):
            clear_seats()
            st.info("クリアしました")

    st.markdown("---")

    # =======================
    # 机1
    # =======================
    st.subheader("机1")

    # --- 上段（奥） ---
    upper = st.columns(3)
    for i,pos in enumerate(["U1","U2","U3"]):
        sid = f"T1-{pos}"
        occ = seats[sid]
        icon = "🟦" if occ else "🟥"
        label = f"{icon} {SEAT_LABEL_MAP[sid]}\n{occ or ''}"
        flash = "flash" if st.session_state.flash[sid] else ""

        with upper[i]:
            st.markdown(f"<div class='big-seat {flash}'>", unsafe_allow_html=True)
            if st.button(label, key=f"btn_{sid}"):
                st.session_state.flash[sid] = True
                if selected != "（選択なし）":
                    assign(selected, sid)
                else:
                    seats[sid] = ""
            st.markdown("</div>", unsafe_allow_html=True)

            notes[sid] = st.text_input("メモ", notes[sid], key=f"note_{sid}")

    # ===== 机の板（奥と手前の間） =====
    st.markdown("<div class='table-board'></div>", unsafe_allow_html=True)

    # --- 下段（手前） ---
    lower = st.columns(3)
    for i,pos in enumerate(["S1","S2","S3"]):
        sid = f"T1-{pos}"
        occ = seats[sid]
        icon = "🟦" if occ else "🟥"
        label = f"{icon} {SEAT_LABEL_MAP[sid]}\n{occ or ''}"
        flash = "flash" if st.session_state.flash[sid] else ""

        with lower[i]:
            st.markdown(f"<div class='big-seat {flash}'>", unsafe_allow_html=True)
            if st.button(label, key=f"btn2_{sid}"):
                st.session_state.flash[sid] = True
                if selected != "（選択なし）":
                    assign(selected, sid)
                else:
                    seats[sid] = ""
            st.markdown("</div>", unsafe_allow_html=True)

            notes[sid] = st.text_input("メモ", notes[sid], key=f"note2_{sid}")

    st.markdown("<div style='height:40px;'></div>", unsafe_allow_html=True)


    # =======================
    # 机2
    # =======================
    st.subheader("机2")

    # --- 上段（奥） ---
    upper = st.columns(3)
    for i,pos in enumerate(["U1","U2","U3"]):
        sid = f"T2-{pos}"
        occ = seats[sid]
        icon = "🟦" if occ else "🟥"
        label = f"{icon} {SEAT_LABEL_MAP[sid]}\n{occ or ''}"
        flash = "flash" if st.session_state.flash[sid] else ""

        with upper[i]:
            st.markdown(f"<div class='big-seat {flash}'>", unsafe_allow_html=True)
            if st.button(label, key=f"btn3_{sid}"):
                st.session_state.flash[sid] = True
                if selected != "（選択なし）":
                    assign(selected, sid)
                else:
                    seats[sid] = ""
            st.markdown("</div>", unsafe_allow_html=True)

            notes[sid] = st.text_input("メモ", notes[sid], key=f"note3_{sid}")

    # ===== 机の板（奥と手前の間） =====
    st.markdown("<div class='table-board'></div>", unsafe_allow_html=True)

    # --- 下段（手前） ---
    lower = st.columns(3)
    for i,pos in enumerate(["S1","S2","S3"]):
        sid = f"T2-{pos}"
        occ = seats[sid]
        icon = "🟦" if occ else "🟥"
        label = f"{icon} {SEAT_LABEL_MAP[sid]}\n{occ or ''}"
        flash = "flash" if st.session_state.flash[sid] else ""

        with lower[i]:
            st.markdown(f"<div class='big-seat {flash}'>", unsafe_allow_html=True)
            if st.button(label, key=f"btn4_{sid}"):
                st.session_state.flash[sid] = True
                if selected != "（選択なし）":
                    assign(selected, sid)
                else:
                    seats[sid] = ""
            st.markdown("</div>", unsafe_allow_html=True)

            notes[sid] = st.text_input("メモ", notes[sid], key=f"note4_{sid}")
