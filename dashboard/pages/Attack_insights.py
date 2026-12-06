from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

# dashboard/pages/<this file> -> repository root is two levels up
BASE_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DIR = BASE_DIR / "data" / "processed"

ATTACK_ORDER = ["Normal", "DoS", "Probe", "R2L", "U2R"]
USE_COLUMNS = [
    "label", "attack_type", "protocol_type", "service", "flag", "difficulty",
    "duration", "src_bytes", "dst_bytes", "count", "srv_count",
    "serror_rate", "rerror_rate", "same_srv_rate", "diff_srv_rate",
    "logged_in", "root_shell", "num_failed_logins",
]
BEHAVIOR_FEATURES = [
    "duration", "src_bytes", "dst_bytes", "count", "srv_count",
    "serror_rate", "rerror_rate", "same_srv_rate", "diff_srv_rate",
    "logged_in", "root_shell", "num_failed_logins",
]

st.set_page_config(page_title="Attack Insights | SentinelNet-AI", page_icon="🔎", layout="wide")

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

# Dark matplotlib theme to match the dashboard
plt.rcParams.update({
    "figure.facecolor": "#1E293B",
    "axes.facecolor": "#1E293B",
    "axes.edgecolor": "#475569",
    "axes.labelcolor": "#F8FAFC",
    "axes.titlecolor": "#F8FAFC",
    "text.color": "#F8FAFC",
    "xtick.color": "#CBD5E1",
    "ytick.color": "#CBD5E1",
    "grid.color": "#CBD5E1",
    "legend.frameon": False,
    "legend.labelcolor": "#F8FAFC",
    "axes.prop_cycle": plt.cycler(color=["#10B981", "#38BDF8", "#F59E0B", "#EF4444", "#A78BFA"]),
    "boxplot.boxprops.color": "#CBD5E1",
    "boxplot.whiskerprops.color": "#CBD5E1",
    "boxplot.capprops.color": "#CBD5E1",
    "boxplot.medianprops.color": "#10B981",
    "boxplot.flierprops.markeredgecolor": "#94A3B8",
})

st.title("🔎 Attack Insights")
st.markdown(
    '<p class="analysis-note">Descriptive analysis of the NSL-KDD attack records. '
    'This page does not retrain the model or make live predictions.</p>',
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading datasets...")
def load_data():
    frames = {}
    for split in ("train", "test"):
        path = PROCESSED_DIR / f"{split}_labeled.csv"
        if not path.is_file():
            raise FileNotFoundError(f"Dataset not found: {path}")
        df = pd.read_csv(path, usecols=USE_COLUMNS)
        for col in ["label", "attack_type", "protocol_type", "service", "flag"]:
            df[col] = df[col].astype("string").fillna("Unknown")
        df["difficulty"] = pd.to_numeric(df["difficulty"], errors="coerce")
        frames[split] = df
    return frames["train"], frames["test"]


try:
    train, test = load_data()
except Exception as exc:
    st.error(f"Could not load the datasets: {exc}")
    st.stop()


def show_fig(fig):
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def show_table(df: pd.DataFrame, name: str):
    """Show a table with a CSV download button."""
    st.dataframe(df, use_container_width=True)
    st.download_button(
        "Download CSV",
        df.to_csv().encode("utf-8"),
        file_name=f"{name}.csv",
        mime="text/csv",
        key=f"dl_{name}",
    )


c1, c2 = st.columns(2)
c1.metric("Training records", f"{len(train):,}")
c2.metric("Testing records", f"{len(test):,}")
st.divider()

tab_family, tab_sub, tab_net, tab_behavior, tab_diff, tab_mix = st.tabs([
    "Attack families", "Subtypes", "Services & protocols",
    "Network behaviour", "Difficulty", "Train vs Test",
])

# 1. Attack family distribution
with tab_family:
    st.subheader("Training records by attack family")
    family_counts = (
        train["attack_type"].value_counts()
        .reindex(ATTACK_ORDER, fill_value=0)
        .rename("records").rename_axis("attack_type")
    )
    fig, ax = plt.subplots(figsize=(9, 4))
    family_counts.plot(kind="bar", ax=ax, color="#10B981")
    ax.set(xlabel="Attack family", ylabel="Records")
    ax.tick_params(axis="x", rotation=0)
    ax.grid(axis="y", alpha=0.2)
    show_fig(fig)
    show_table(family_counts.to_frame(), "attack_family_counts")

# 2. Subtypes
with tab_sub:
    st.subheader("Top 15 original attack subtypes (excluding Normal)")
    subtypes = (
        train.loc[train["attack_type"] != "Normal", "label"]
        .value_counts().head(15)
        .rename("records").rename_axis("attack_label")
    )
    fig, ax = plt.subplots(figsize=(10, 6))
    subtypes.sort_values().plot(kind="barh", ax=ax, color="#10B981")
    ax.set(xlabel="Records", ylabel="Original attack label")
    ax.grid(axis="x", alpha=0.2)
    show_fig(fig)
    show_table(subtypes.to_frame(), "top_attack_subtypes")

# 3. Services and protocols
with tab_net:
    left, right = st.columns(2)
    attack_only = train[train["attack_type"] != "Normal"]

    with left:
        st.subheader("Top services in attack records")
        top_services = (
            attack_only["service"].value_counts().head(12)
            .rename("attack_records").rename_axis("service")
        )
        fig, ax = plt.subplots(figsize=(6, 5))
        top_services.sort_values().plot(kind="barh", ax=ax, color="#10B981")
        ax.set(xlabel="Attack records", ylabel="Service")
        ax.grid(axis="x", alpha=0.2)
        show_fig(fig)
        show_table(top_services.to_frame(), "top_attack_services")

    with right:
        st.subheader("Attack families by protocol")
        protocol_attack = (
            pd.crosstab(train["protocol_type"], train["attack_type"])
            .reindex(columns=ATTACK_ORDER, fill_value=0)
        )
        fig, ax = plt.subplots(figsize=(6, 5))
        protocol_attack.plot(kind="bar", stacked=True, ax=ax)
        ax.set(xlabel="Protocol", ylabel="Records")
        ax.tick_params(axis="x", rotation=0)
        ax.legend(title="Attack family")
        ax.grid(axis="y", alpha=0.2)
        show_fig(fig)
        show_table(protocol_attack, "protocol_by_attack_family")

# 4. Network behaviour
with tab_behavior:
    st.subheader("Median connection error rates by attack family")
    family_profile = (
        train.groupby("attack_type")[BEHAVIOR_FEATURES].median().reindex(ATTACK_ORDER)
    )
    fig, ax = plt.subplots(figsize=(9, 5))
    family_profile[["serror_rate", "rerror_rate"]].plot(kind="bar", ax=ax)
    ax.set(xlabel="Attack family", ylabel="Median rate", ylim=(0, 1))
    ax.tick_params(axis="x", rotation=0)
    ax.grid(axis="y", alpha=0.2)
    show_fig(fig)
    st.markdown("**Median network behaviour by family**")
    show_table(family_profile.round(3), "median_network_profile_by_family")

# 5. Difficulty
with tab_diff:
    st.subheader("NSL-KDD difficulty score by attack family")
    st.caption("This is the dataset's own difficulty rating, not model confidence.")
    difficulty_profile = (
        train.groupby("attack_type")["difficulty"]
        .agg(["count", "mean", "median", "min", "max"])
        .reindex(ATTACK_ORDER)
    )
    groups = [
        train.loc[train["attack_type"] == a, "difficulty"].dropna().values
        for a in ATTACK_ORDER
    ]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.boxplot(groups)
    ax.set_xticklabels(ATTACK_ORDER)
    ax.set(xlabel="Attack family", ylabel="Difficulty")
    ax.grid(axis="y", alpha=0.2)
    show_fig(fig)
    show_table(difficulty_profile.round(2), "difficulty_by_attack_family")

# 6. Train vs test
with tab_mix:
    st.subheader("Attack-family share: Training vs Testing")
    train_mix = train["attack_type"].value_counts(normalize=True).reindex(ATTACK_ORDER, fill_value=0) * 100
    test_mix = test["attack_type"].value_counts(normalize=True).reindex(ATTACK_ORDER, fill_value=0) * 100
    mix = pd.DataFrame({"Training (%)": train_mix, "Testing (%)": test_mix})
    fig, ax = plt.subplots(figsize=(9, 5))
    mix.plot(kind="bar", ax=ax)
    ax.set(xlabel="Attack family", ylabel="Share of records (%)")
    ax.tick_params(axis="x", rotation=0)
    ax.grid(axis="y", alpha=0.2)
    show_fig(fig)
    show_table(mix.round(2), "training_testing_attack_mix")

st.caption("Data source: data/processed/train_labeled.csv and test_labeled.csv")
