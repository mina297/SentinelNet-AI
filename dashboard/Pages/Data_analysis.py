from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

# dashboard/pages/<this file> -> repository root is two levels up
BASE_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
ATTACK_ORDER = ["Normal", "DoS", "Probe", "R2L", "U2R"]

st.set_page_config(page_title="Data Analysis | SentinelNet-AI", page_icon="📊", layout="wide")

st.markdown(
    """
    <style>
      .stApp { background-color: #0F172A; color: #F8FAFC; }
      [data-testid="stSidebar"] { background-color: #1E293B; }
      h1, h2, h3 { color: #10B981 !important; }
      [data-testid="stMetric"] { background:#1E293B; border:1px solid #334155;
        padding:14px; border-radius:10px; }
      .analysis-note { color:#CBD5E1; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("📊 Data Analysis")
st.markdown(
    '<p class="analysis-note">Explore the NSL-KDD records used by SentinelNet-AI. '
    'All charts below are calculated from the CSV files included with this project.</p>',
    unsafe_allow_html=True,
)

@st.cache_data(show_spinner="Loading dataset...")
def load_dataset(split: str) -> pd.DataFrame:
    file_path = PROCESSED_DIR / f"{split}_labeled.csv"
    if not file_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}. Make sure the repository's data/processed folder is present."
        )
    required = ["attack_type", "protocol_type", "service"]
    frame = pd.read_csv(file_path, usecols=required)
    for col in required:
        frame[col] = frame[col].astype("string").fillna("Unknown")
    return frame

split_label = st.radio(
    "Dataset",
    options=["Training", "Testing"],
    horizontal=True,
    help="Switch between the included training and testing datasets.",
)
split = "train" if split_label == "Training" else "test"

try:
    df = load_dataset(split)
except Exception as exc:
    st.error(f"Could not load the {split_label.lower()} dataset: {exc}")
    st.stop()

n_records = len(df)
n_attacks = int((df["attack_type"] != "Normal").sum())
n_normal = int((df["attack_type"] == "Normal").sum())
attack_rate = (n_attacks / n_records * 100) if n_records else 0.0

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total connections", f"{n_records:,}")
m2.metric("Normal connections", f"{n_normal:,}")
m3.metric("Attack connections", f"{n_attacks:,}")
m4.metric("Attack rate", f"{attack_rate:.2f}%")
st.divider()

# 1) Attack category distribution
st.subheader("1. Attack Distribution")
attack_counts = (
    df["attack_type"].value_counts()
    .reindex(ATTACK_ORDER, fill_value=0)
    .rename_axis("Attack category")
    .rename("Connections")
)
st.bar_chart(attack_counts, x_label="Attack category", y_label="Number of connections")
st.caption("Shows the number of records in each target class. A highly uneven distribution indicates class imbalance.")

left, right = st.columns(2)
with left:
    # 2) Protocol composition
    st.subheader("2. Network Protocol Distribution")
    protocol_counts = df["protocol_type"].value_counts().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(5.5, 4.0))
    fig.patch.set_facecolor("#1E293B")
    ax.set_facecolor("#1E293B")
    wedges, _, _ = ax.pie(
        protocol_counts.values,
        labels=None,
        autopct=lambda pct: f"{pct:.1f}%" if pct >= 3 else "",
        startangle=90,
        pctdistance=0.75,
        wedgeprops={"width": 0.42, "edgecolor": "#0F172A", "linewidth": 2},
        textprops={"color": "#F8FAFC"},
    )
    ax.legend(wedges, [f"{name} ({value:,})" for name, value in protocol_counts.items()],
              title="Protocol", loc="center left", bbox_to_anchor=(0.92, 0.5),
              frameon=False, labelcolor="#F8FAFC")
    ax.set_aspect("equal")
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)
    st.caption("Share of TCP, UDP and ICMP connections in the selected split.")

with right:
    # 3) Most common services
    st.subheader("3. Top 10 Network Services")
    service_counts = df["service"].value_counts().head(10).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(5.5, 4.0))
    fig.patch.set_facecolor("#1E293B")
    ax.set_facecolor("#1E293B")
    bars = ax.barh(service_counts.index.astype(str), service_counts.values, color="#10B981")
    ax.set_xlabel("Connections", color="#F8FAFC")
    ax.tick_params(axis="x", colors="#CBD5E1")
    ax.tick_params(axis="y", colors="#F8FAFC")
    ax.spines[:].set_color("#475569")
    ax.grid(axis="x", alpha=0.18, color="#CBD5E1")
    ax.set_axisbelow(True)
    for bar, value in zip(bars, service_counts.values):
        ax.text(value, bar.get_y() + bar.get_height()/2, f" {value:,}",
                va="center", ha="left", color="#F8FAFC", fontsize=8)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)
    st.caption("The ten most frequent destination services in the selected split.")

with st.expander("View exact chart values"):
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**Attack categories**")
        st.dataframe(attack_counts.rename("Connections").reset_index(), hide_index=True, use_container_width=True)
    with c2:
        st.markdown("**Protocols**")
        st.dataframe(protocol_counts.rename("Connections").rename_axis("Protocol").reset_index(), hide_index=True, use_container_width=True)
    with c3:
        st.markdown("**Top services**")
        st.dataframe(service_counts.sort_values(ascending=False).rename("Connections").rename_axis("Service").reset_index(), hide_index=True, use_container_width=True)

st.caption(f"Data source: data/processed/{split}_labeled.csv · {split_label} split · {n_records:,} records")
