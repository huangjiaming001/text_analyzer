import streamlit as st
import docx
import PyPDF2
import jieba
from collections import Counter
import re
import io

# --- 页面基础配置 ---
st.set_page_config(
    page_title="智能文本分析器",
    page_icon="📝",
    layout="centered"
)

# --- 核心提取逻辑 ---
@st.cache_data # 使用缓存加速文件读取
def extract_text(uploaded_file, file_type):
    text = ""
    try:
        if file_type == "txt":
            # 读取字节并解码为字符串
            text = uploaded_file.getvalue().decode("utf-8", errors="ignore")
        elif file_type == "pdf":
            reader = PyPDF2.PdfReader(uploaded_file)
            for page in reader.pages:
                text += page.extract_text() or "" + "\n"
        elif file_type == "docx":
            doc = docx.Document(uploaded_file)
            for para in doc.paragraphs:
                text += para.text + "\n"
    except Exception as e:
        st.error(f"文件解析失败: {str(e)}")
    return text

# --- 侧边栏与标题 ---
st.title("✨ 智能文本分析工具")
st.markdown("支持上传 **Word (docx)**、**PDF** 或 **TXT** 格式，快速进行词频统计与内容检索。")

st.sidebar.header("📂 1. 上传文件")
uploaded_file = st.sidebar.file_uploader("请选择要分析的文本文件", type=["txt", "pdf", "docx"])

# --- 主体功能区 ---
if uploaded_file is not None:
    # 获取文件类型
    file_ext = uploaded_file.name.split('.')[-1].lower()
    
    with st.spinner("正在解析文件，请稍候..."):
        text_content = extract_text(uploaded_file, file_ext)
    
    if text_content:
        st.sidebar.success(f"文件读取成功！共计 {len(text_content)} 字。")
        
        # 使用标签页(Tabs)让界面更整洁
        tab1, tab2, tab3 = st.tabs(["📊 词频分析", "🔍 关键字检索", "📄 原始文本预览"])

        # 标签页 1：词频分析
        with tab1:
            st.subheader("高频词汇统计 (Top 20)")
            
            # 使用 jieba 分词
            words = jieba.lcut(text_content)
            # 基础停用词表
            stop_words = set(["，", "。", "！", "？", "、", "：", "“", "”", "（", "）", "\n", " ", "的", "了", "和", "是", "在", "我", "有", "也", "就", "不", "人", "都", "一", "一个", "上", "这", "到"])
            valid_words = [word for word in words if len(word) > 1 and word not in stop_words]
            
            if valid_words:
                word_counts = Counter(valid_words)
                top_20 = word_counts.most_common(20)
                
                # 将结果转换为字典并展示为精美的柱状图
                chart_data = {word: count for word, count in top_20}
                st.bar_chart(chart_data)
                
                # 同时提供表格视图
                with st.expander("查看详细数据表格"):
                    st.table(top_20)
            else:
                st.info("没有提取到有效的词汇。")

        # 标签页 2：关键字检索
        with tab2:
            st.subheader("按关键字提取段落")
            search_keyword = st.text_input("请输入关键字 (按回车键搜索):", placeholder="例如：人工智能")
            
            if search_keyword:
                # 按标点切分句子
                sentences = re.split(r'([。！？\n])', text_content)
                sentences = ["".join(i) for i in zip(sentences[0::2], sentences[1::2])]
                
                matches = [s.strip() for s in sentences if search_keyword in s and s.strip()]
                
                if matches:
                    st.success(f"找到了 {len(matches)} 处包含 '{search_keyword}' 的内容：")
                    for i, match in enumerate(matches, 1):
                        # 使用 markdown 语法高亮关键字
                        highlighted_match = match.replace(search_keyword, f"**<span style='color:red'>{search_keyword}</span>**")
                        st.markdown(f"> **[{i}]** {highlighted_match}", unsafe_allow_html=True)
                else:
                    st.warning("未在文本中找到该关键字。")

        # 标签页 3：文本预览
        with tab3:
            st.subheader("文本内容预览")
            # 限制预览字数防止浏览器卡顿
            preview_length = st.slider("选择预览字数", 500, 5000, 1000)
            st.text_area("前段内容", text_content[:preview_length] + "......", height=300)

else:
    st.info("👈 请在左侧侧边栏上传您的文件以开始分析。")