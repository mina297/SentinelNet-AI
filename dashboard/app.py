import streamlit as st
import shap 
import joblib 
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import io
BASE_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS_DIR = BASE_DIR / "models" / "artifacts" # Where the model was stored

st.set_page_config(page_title="SentinelNet-AI", layout="wide", page_icon="🛰️")
st.title("🛰️ SentinelNet-AI")

@st.cache_data(show_spinner=False)
def training_category_counts():
    labels = pd.read_csv(
        BASE_DIR / "data" / "processed" / "train_labeled.csv",
        usecols=["attack_type"],
    )["attack_type"]
    return (
        labels.value_counts()
        .reindex(["Normal", "DoS", "Probe", "R2L", "U2R"], fill_value=0)
        .rename_axis("Attack category")
        .rename("Training connections")
        .to_frame()
    )
@st.cache_resource
def load_model():
    return joblib.load(ARTIFACTS_DIR / "final_model.pkl")

@st.cache_resource
def load_background():
    return joblib.load(ARTIFACTS_DIR / "shap_background.pkl")

st.subheader("Training data: connection categories")
st.bar_chart(
    training_category_counts(),
    x_label="Attack category",
    y_label="Training connections",
)
st.caption(
    "Source: NSL-KDD training records in data/processed/train_labeled.csv. "
    "These are historical dataset counts, not live alerts."
)

st.write(
    "Network intrusion detection with a Histogram-based Gradient Boosting classifier. "
    "The model predicts whether a network connection is normal or an attack "
    "(DoS, Probe, R2L or U2R) and uses SHAP values to explain which features "
    "drove the prediction. Set the connection features in the sidebar, then click Predict."
)
st.markdown(
"""
<style>
    .stApp {
        background-color: #0F172A;
        color: #F8FAFC;
    }
    [data-testid="stSidebar"] {
        background-color: #1E293B;
        border-right: 1px solid #334155;
    }

    h1, h2, h3 {
        color: #10B981 !important;
    }

    .stSelectbox label, .stSlider label, .stNumberInput label {
        color: #CBD5E1 !important;
        font-weight: 600;
    }

   
    [data-testid="stMetric"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        padding: 15px;
        border-radius: 10px;
    }

    div.stSlider > div[data-baseweb="slider"] > div {
        background-color: #10B981 !important;
    }
    .stProgress > div > div > div > div {
        background-color: #10B981 !important;
    }
     [data-testid="stElementContainer"]:has(.stButton) {
        width: 100% !important;
    }
    .stButton > button {
        background-color: #10B981;
        color: #0F172A;
        width: 100%;
        min-height: 3.2rem;
        border: none;
        border-radius: 10px;
        transition: all 0.2s ease;
    }
    .stButton > button p {
        font-size: 1.3rem !important;
        font-weight: 700 !important;
    }
</style>
""",
    unsafe_allow_html=True,

)
PROTOCOLS = ["icmp", "tcp", "udp"]
FLAGS = ["SF", "S0", "REJ", "RSTR", "RSTO", "S1", "SH", "S2", "RSTOS0", "S3", "OTH"]
SERVICES = ["IRC", "X11", "Z39_50", "aol", "auth", "bgp", "courier", "csnet_ns", "ctf",
    "daytime", "discard", "domain", "domain_u", "echo", "eco_i", "ecr_i", "efs",
    "exec", "finger", "ftp", "ftp_data", "gopher", "harvest", "hostnames", "http",
    "http_2784", "http_443", "http_8001", "imap4", "iso_tsap", "klogin", "kshell",
    "ldap", "link", "login", "mtp", "name", "netbios_dgm", "netbios_ns",
    "netbios_ssn", "netstat", "nnsp", "nntp", "ntp_u", "other", "pm_dump", "pop_2",
    "pop_3", "printer", "private", "red_i", "remote_job", "rje", "shell", "smtp",
    "sql_net", "ssh", "sunrpc", "supdup", "systat", "telnet", "tftp_u", "tim_i",
    "time", "urh_i", "urp_i", "uucp", "uucp_path", "vmnet", "whois",
]
st.sidebar.header('User Input Parameters')
def yes_no(x):
    return "Yes" if x==1 else "No"
def user_input_features():
    # ---------- Basic connection info ----------
    with st.sidebar.expander("Basic connection info", expanded=True):
        protocol_type = st.selectbox("protocol_type", PROTOCOLS, index=1)
        service = st.selectbox("service", SERVICES, index=SERVICES.index("http"))
        flag = st.selectbox("flag", FLAGS)
        duration = st.number_input("duration (seconds)", min_value=0, value=0, step=1)
        src_bytes = st.number_input("src_bytes", min_value=0, value=44, step=1)
        dst_bytes = st.number_input("dst_bytes", min_value=0, value=0, step=1)
        land = st.selectbox("land (same src/dst host & port)", [0, 1], format_func=yes_no)
        wrong_fragment = st.slider("wrong_fragment", 0, 3, 0)
        urgent = st.slider("urgent", 0, 3, 0)

    # ---------- Content features (login / privilege activity) ----------
    with st.sidebar.expander("Content features"):
        hot = st.slider("hot", 0, 77, 0)
        num_failed_logins = st.slider("num_failed_logins", 0, 5, 0)
        logged_in = st.selectbox("logged_in", [0, 1], format_func=yes_no)
        num_compromised = st.number_input("num_compromised", min_value=0, value=0, step=1)
        root_shell = st.selectbox("root_shell", [0, 1], format_func=yes_no)
        su_attempted = st.slider("su_attempted", 0, 2, 0)
        num_root = st.number_input("num_root", min_value=0, value=0, step=1)
        num_file_creations = st.slider("num_file_creations", 0, 43, 0)
        num_shells = st.slider("num_shells", 0, 2, 0)
        num_access_files = st.slider("num_access_files", 0, 9, 0)
        is_host_login = st.selectbox("is_host_login", [0, 1], format_func=yes_no)
        is_guest_login = st.selectbox("is_guest_login", [0, 1], format_func=yes_no)

    # ---------- Time-window traffic features (last 2 seconds) ----------
    with st.sidebar.expander("Traffic features (2-second window)"):
        count = st.slider("count", 0, 511, 14)
        srv_count = st.slider("srv_count", 0, 511, 8)
        serror_rate = st.slider("serror_rate", 0.0, 1.0, 0.0, 0.01)
        srv_serror_rate = st.slider("srv_serror_rate", 0.0, 1.0, 0.0, 0.01)
        rerror_rate = st.slider("rerror_rate", 0.0, 1.0, 0.0, 0.01)
        srv_rerror_rate = st.slider("srv_rerror_rate", 0.0, 1.0, 0.0, 0.01)
        same_srv_rate = st.slider("same_srv_rate", 0.0, 1.0, 1.0, 0.01)
        diff_srv_rate = st.slider("diff_srv_rate", 0.0, 1.0, 0.0, 0.01)
        srv_diff_host_rate = st.slider("srv_diff_host_rate", 0.0, 1.0, 0.0, 0.01)

    # ---------- Host-based feature (the only dst_host_* column you kept) ----------
    with st.sidebar.expander("Host features"):
        dst_host_rerror_rate = st.slider("dst_host_rerror_rate", 0.0, 1.0, 0.0, 0.01)

    data = {
        "duration": duration,
        "protocol_type": protocol_type,
        "service": service,
        "flag": flag,
        "src_bytes": src_bytes,
        "dst_bytes": dst_bytes,
        "land": land,
        "wrong_fragment": wrong_fragment,
        "urgent": urgent,
        "hot": hot,
        "num_failed_logins": num_failed_logins,
        "logged_in": logged_in,
        "num_compromised": num_compromised,
        "root_shell": root_shell,
        "su_attempted": su_attempted,
        "num_root": num_root,
        "num_file_creations": num_file_creations,
        "num_shells": num_shells,
        "num_access_files": num_access_files,
        "num_outbound_cmds": 0,  # always 0 in the training data
        "is_host_login": is_host_login,
        "is_guest_login": is_guest_login,
        "count": count,
        "srv_count": srv_count,
        "serror_rate": serror_rate,
        "srv_serror_rate": srv_serror_rate,
        "rerror_rate": rerror_rate,
        "srv_rerror_rate": srv_rerror_rate,
        "same_srv_rate": same_srv_rate,
        "diff_srv_rate": diff_srv_rate,
        "srv_diff_host_rate": srv_diff_host_rate,
        "dst_host_rerror_rate": dst_host_rerror_rate,
    }
    return pd.DataFrame(data, index=[0])
input_df = user_input_features()
with st.expander("View input record (32 features)"):
    st.dataframe(input_df.T)
model = load_model()
CLASS_NAMES = {0: "DoS", 1: "Normal", 2: "Probe", 3: "R2L", 4: "U2R"}
CLASS_INFO = {
    "Normal": "Legitimate traffic with no sign of an attack.",
    "DoS": "Denial of Service: the connection tries to overwhelm a service so real users cannot use it.",
    "Probe": "Probing: the connection scans the target for open ports or weaknesses.",
    "R2L": "Remote to Local: an outside machine tries to gain unauthorized access to a local account.",
    "U2R": "User to Root: a normal user account tries to gain administrator (root) privileges.",
}
if st.button("🔍 Predict", type="primary"):
    prediction = model.predict(input_df)[0]
    probabilities = model.predict_proba(input_df)[0]

    label = CLASS_NAMES[prediction]
    confidence = probabilities[list(model.classes_).index(prediction)]

    if label == "Normal":
        color = "#10B981"
        headline = "✅ This connection looks NORMAL"
    else:
        color = "#EF4444"
        headline = f"🚨 This connection is an ATTACK of type {label}"

    st.markdown(
        f"""
    <div style="background-color:#1E293B; border:2px solid {color}; border-radius:12px; padding:20px 24px;">
    <div style="color:{color}; font-size:2rem; font-weight:700;">{headline}</div>
    <div style="color:#CBD5E1; font-size:1.1rem; margin-top:6px;">{CLASS_INFO[label]}</div>
    <div style="color:#F8FAFC; font-size:1.1rem; margin-top:10px;">Model confidence: <b>{confidence:.1%}</b></div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    probability_df = pd.DataFrame(
        {"Probability ": probabilities}, 
        index=[CLASS_NAMES[c] for c in model.classes_]
    )
    st.bar_chart(probability_df)
    st.divider() 
    
    # Shap explanation part for the prediction
    st.subheader(f"Why did the model predict {CLASS_NAMES[prediction]}?")
    st.markdown(
        f"This chart shows how each input feature moved the score of **{CLASS_NAMES[prediction]}**. "
        "It starts at the average score on typical training traffic (**E[f(X)]**, bottom) and "
        "ends at this connection's score (**f(x)**, top). "
        "**Red** bars raise the score and **blue** bars lower it, and longer bars mean a bigger effect. "
        "The class with the highest final score is the prediction."
    )
    clf = model.named_steps["classifier"]
    preprocessor = model.named_steps["preprocessing"]
    feature_names = [n.split("__")[-1] for n in preprocessor.get_feature_names_out()]
    shap_prediction = prediction
    class_idx = class_idx = list(clf.classes_).index(shap_prediction)
    Z_row = pd.DataFrame(preprocessor.transform(input_df), columns=feature_names)
    def feature_value(name):
        """Original input value if the column exists, otherwise the transformed value."""
        if name in input_df.columns:
            return input_df[name].iloc[0]
        return Z_row[name].iloc[0]
    background = load_background()
    explainer = shap.Explainer(
        clf.decision_function,
        shap.maskers.Independent(background),
        algorithm="permutation",
    )
    shap_exp = explainer(Z_row, max_evals=321)
    one_exp = shap_exp[:,:,class_idx]
    shap.plots.waterfall(one_exp[0], max_display=10, show=False)
    fig = plt.gcf()
    fig.set_size_inches(6, 4)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    st.image(buf, width=700)
    


    ## The most important feature
    shap_values = one_exp[0].values
    top_i = int(np.argmax(np.abs(shap_values)))
    up_i = int(np.argmax(shap_values))
    down_i = int(np.argmin(shap_values))
    label = CLASS_NAMES[prediction]
    st.markdown(
        f"**Most important feature:** `{feature_names[top_i]}` "
        f"(value: {feature_value(feature_names[top_i])}). "
        f"It changed the score of **{label}** by {shap_values[top_i]:+.2f}."
    )
    if shap_values[up_i] > 0:
        st.markdown(
            f"**Biggest push toward {label}:** `{feature_names[up_i]}` "
            f"(value: {feature_value(feature_names[up_i])}), {shap_values[up_i]:+.2f}."
        )
    if shap_values[down_i] < 0:
        st.markdown(
            f"**Biggest push against {label}:** `{feature_names[down_i]}` "
            f"(value: {feature_value(feature_names[down_i])}), {shap_values[down_i]:+.2f}."
        )
    st.caption(
    "Red bars raise the score of the predicted class and blue bars lower it. "
    "The final prediction is the class with the highest score."
    )