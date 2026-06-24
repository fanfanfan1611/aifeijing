import streamlit as st
import requests

# ===== 从 Streamlit Secrets 读取密钥（安全，不暴露在代码中） =====
PASSWORD = st.secrets["PASSWORD"]
API_KEY = st.secrets["API_KEY"]
# ================================================================

st.set_page_config(page_title="AI分镜大师", layout="centered")

# ----- 密码锁 -----
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔒 请输入访问密码")
    pwd = st.text_input("密码", type="password")
    if st.button("进入"):
        if pwd == PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("❌ 密码错误")
    st.stop()

# ----- 认证通过后 -----
st.markdown("## 💖 欢迎我的小宝打开你的专属网址")
st.markdown("---")
st.title("🎬 我的AI分镜网站")
st.caption("调用 DeepSeek API · 生成详细电影级分镜")

user_input = st.text_area("📖 把小说粘贴到这里：", height=250)

if st.button("🚀 生成分镜", type="primary"):
    if not user_input or not user_input.strip():
        st.warning("⚠️ 请先输入小说内容！")
    else:
        with st.spinner("🧠 正在调用 AI 生成分镜..."):
            try:
                response = requests.post(
                    url="https://api.deepseek.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "deepseek-chat",
                        "messages": [
                            {"role": "system", "content": "你是一位顶级电影导演兼分镜师。"},
                            {"role": "user", "content": f"""请将以下小说片段转化为极其详尽的分镜脚本。

每个镜头包含：镜头号、景别、画面构图、人物动作与表情、对话台词、音效与配乐。
每个镜头描述不少于100字，用"---"分隔。

小说内容：
{user_input}"""}
                        ],
                        "stream": False,
                        "max_tokens": 4096,
                        "temperature": 0.8
                    },
                    timeout=180
                )
                result = response.json()
                if "error" in result:
                    st.error(f"❌ API 错误：{result['error'].get('message', '未知错误')}")
                else:
                    ai_reply = result["choices"][0]["message"]["content"]
                    st.success("✅ 分镜生成完成！")
                    st.markdown("### 📦 分镜结果")
                    st.write(ai_reply)
            except Exception as e:
                st.error(f"❌ 发生错误：{e}")