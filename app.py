import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ── 페이지 설정 ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI 기술 보고서 생성기",
    page_icon="📋",
    layout="wide",
)

# ── 커스텀 CSS (시원한 느낌) ─────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* 배경 */
    .stApp {
        background: linear-gradient(135deg, #e8f4fd 0%, #dbeeff 40%, #e0f7fa 100%);
    }

    /* 헤더 배너 */
    .header-banner {
        background: linear-gradient(90deg, #0077b6, #00b4d8, #48cae4);
        border-radius: 16px;
        padding: 32px 40px;
        margin-bottom: 28px;
        box-shadow: 0 6px 24px rgba(0,180,216,0.25);
    }
    .header-banner h1 {
        color: #ffffff;
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .header-banner p {
        color: #caf0f8;
        font-size: 1rem;
        margin: 6px 0 0 0;
    }

    /* 섹션 카드 */
    .card {
        background: rgba(255,255,255,0.82);
        backdrop-filter: blur(12px);
        border-radius: 14px;
        padding: 24px 28px;
        margin-bottom: 20px;
        box-shadow: 0 2px 14px rgba(0,119,182,0.08);
        border: 1px solid rgba(0,180,216,0.15);
    }
    .card h3 {
        color: #0077b6;
        font-size: 1.05rem;
        font-weight: 700;
        margin-bottom: 14px;
        border-left: 4px solid #00b4d8;
        padding-left: 10px;
    }

    /* 결과 박스 */
    .result-box {
        background: linear-gradient(135deg, #f0faff, #e8f7fd);
        border: 1.5px solid #90e0ef;
        border-radius: 14px;
        padding: 28px 32px;
        line-height: 1.85;
        font-size: 0.97rem;
        color: #03045e;
        white-space: pre-wrap;
        box-shadow: inset 0 2px 8px rgba(0,180,216,0.07);
    }

    /* 버튼 */
    .stButton > button {
        background: linear-gradient(90deg, #0077b6, #00b4d8) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 12px 36px !important;
        font-size: 1rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.3px !important;
        box-shadow: 0 4px 14px rgba(0,119,182,0.3) !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(0,119,182,0.45) !important;
    }

    /* 입력 필드 */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        border-radius: 10px !important;
        border: 1.5px solid #90e0ef !important;
        background: rgba(255,255,255,0.9) !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #00b4d8 !important;
        box-shadow: 0 0 0 3px rgba(0,180,216,0.15) !important;
    }

    /* 라디오 버튼 레이블 */
    .stRadio label {
        font-weight: 500;
        color: #023e8a;
    }

    /* 구분선 */
    hr { border-color: #90e0ef; }

    /* 사이드바 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #023e8a 0%, #0077b6 60%, #00b4d8 100%);
    }
    [data-testid="stSidebar"] * { color: #caf0f8 !important; }
    [data-testid="stSidebar"] h2 { color: #ffffff !important; font-weight: 800; }
    [data-testid="stSidebar"] .stSelectbox > div > div {
        background: rgba(255,255,255,0.12) !important;
        border-color: rgba(202,240,248,0.4) !important;
        color: white !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── 헤더 ─────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="header-banner">
        <h1>📋 AI 기술 보고서 초안 생성기</h1>
        <p>주제를 입력하고 원하는 옵션을 설정하면 GPT-4o가 전문 보고서 초안을 자동 생성합니다.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── 사이드바: 모델 & 옵션 ────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ 생성 설정")
    st.markdown("---")

    temperature = st.slider("창의성 (Temperature)", 0.0, 1.5, 0.7, 0.1,
                            help="높을수록 창의적, 낮을수록 일관적")
    max_tokens = st.selectbox("최대 출력 길이", [1000, 1500, 2000, 3000], index=2,
                               help="보고서 초안의 최대 토큰 수")
    language = st.radio("출력 언어", ["한국어", "English"], index=0)

    st.markdown("---")
    st.caption("Model: **gpt-4o**")
    st.caption("© 2026 AI Report Generator")

# ── 메인 입력 폼 ─────────────────────────────────────────────────────────────
col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown('<div class="card"><h3>📌 보고서 기본 정보</h3>', unsafe_allow_html=True)

    report_title = st.text_input(
        "보고서 제목",
        placeholder="예: 생성형 AI가 제조업에 미치는 영향 분석",
        help="보고서의 핵심 주제를 명확하게 입력하세요.",
    )

    report_topic = st.text_area(
        "보고서 주제 / 세부 내용",
        placeholder="예: ChatGPT, Gemini 등 생성형 AI 도구가 스마트 공장 운영 효율성에 미치는 영향을 분석하고, 국내 제조업 도입 사례를 중심으로 서술.",
        height=130,
        help="보고서에서 다룰 내용을 구체적으로 작성할수록 품질이 높아집니다.",
    )

    report_purpose = st.selectbox(
        "보고서 목적",
        [
            "현황 분석 및 동향 파악",
            "정책 제안 및 전략 수립",
            "기술 도입 검토 및 타당성 분석",
            "학술 연구 및 논문 초안",
            "경영진 보고 및 의사결정 지원",
            "사업 제안서 (RFP / 기획안)",
        ],
        help="보고서를 작성하는 목적을 선택하세요.",
    )
    st.markdown("</div>", unsafe_allow_html=True)

with col_right:
    st.markdown('<div class="card"><h3>🎯 독자 및 스타일 설정</h3>', unsafe_allow_html=True)

    report_audience = st.selectbox(
        "보고서 대상 독자",
        [
            "C-Level 경영진 (CEO, CTO 등)",
            "IT / 개발 전문가",
            "정책 입안자 / 공무원",
            "일반 직원 및 실무자",
            "투자자 / 이해관계자",
            "학술 연구자",
            "일반 대중",
        ],
        help="보고서를 읽을 주요 독자층을 선택하세요.",
    )

    report_style = st.selectbox(
        "작성 스타일",
        [
            "전문적·공식적 (Formal)",
            "간결·요약형 (Executive Summary)",
            "분석적·데이터 중심 (Analytical)",
            "서사적·스토리텔링 (Narrative)",
            "설득형·제안 중심 (Persuasive)",
        ],
        help="보고서의 문체와 구성 방식을 선택하세요.",
    )

    report_sections = st.multiselect(
        "포함할 섹션 선택",
        [
            "요약 (Executive Summary)",
            "배경 및 필요성",
            "현황 분석",
            "주요 기술·트렌드",
            "사례 연구",
            "리스크 및 과제",
            "결론 및 제언",
            "참고 자료 목록",
        ],
        default=[
            "요약 (Executive Summary)",
            "배경 및 필요성",
            "현황 분석",
            "결론 및 제언",
        ],
        help="보고서에 포함할 섹션을 선택하세요.",
    )
    st.markdown("</div>", unsafe_allow_html=True)

# ── 추가 지시사항 ────────────────────────────────────────────────────────────
st.markdown('<div class="card"><h3>✏️ 추가 지시사항 (선택)</h3>', unsafe_allow_html=True)
extra_instructions = st.text_area(
    "추가 지시사항",
    placeholder="예: 국내 사례 위주로 작성해 주세요. 통계 수치는 2024~2025년 기준으로 작성해 주세요.",
    height=90,
    label_visibility="collapsed",
)
st.markdown("</div>", unsafe_allow_html=True)


# ── 프롬프트 빌더 ────────────────────────────────────────────────────────────
def build_prompt(title, topic, purpose, audience, style, sections, extra, lang):
    section_list = "\n".join(f"  - {s}" for s in sections) if sections else "  - (자유 구성)"
    lang_instruction = "한국어로 작성하세요." if lang == "한국어" else "Write in English."

    return f"""당신은 전문 보고서 작성 전문가입니다. 아래 조건에 맞는 AI 기술 보고서 초안을 작성하세요.

[보고서 정보]
- 제목: {title if title else '(미입력 - 주제에서 자동 도출)'}
- 주제 / 세부 내용: {topic}
- 보고서 목적: {purpose}
- 대상 독자: {audience}
- 작성 스타일: {style}

[포함할 섹션]
{section_list}

[추가 지시사항]
{extra if extra else '없음'}

[출력 규칙]
1. {lang_instruction}
2. 각 섹션은 ## 마크다운 헤딩으로 구분하세요.
3. 핵심 키워드는 **굵게** 표시하세요.
4. 전문적이고 읽기 쉬운 문체로 작성하세요.
5. 실제 보고서처럼 구체적인 내용을 포함하세요 (추상적 서술 지양).
6. 보고서 상단에 [보고서 제목], [작성 목적], [대상 독자] 정보를 표시하세요.

지금 바로 보고서 초안을 작성해 주세요."""


# ── 생성 버튼 ────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
col_btn, _ = st.columns([1, 3])
with col_btn:
    generate_btn = st.button("🚀 보고서 초안 생성", use_container_width=True)

# ── 결과 출력 ────────────────────────────────────────────────────────────────
if generate_btn:
    if not report_topic.strip():
        st.warning("⚠️ 보고서 주제를 입력해 주세요.")
    else:
        prompt = build_prompt(
            report_title,
            report_topic,
            report_purpose,
            report_audience,
            report_style,
            report_sections,
            extra_instructions,
            language,
        )

        st.markdown("---")
        st.markdown("### 📄 생성된 보고서 초안")

        with st.spinner("GPT-4o가 보고서를 작성 중입니다..."):
            result_placeholder = st.empty()
            full_response = ""

            stream = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "당신은 AI 기술 분야의 전문 보고서 작성 컨설턴트입니다. 체계적이고 통찰력 있는 보고서를 작성합니다.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )

            for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    full_response += delta
                    result_placeholder.markdown(
                        f'<div class="result-box">{full_response}</div>',
                        unsafe_allow_html=True,
                    )

        # 복사 / 다운로드 버튼
        st.markdown("<br>", unsafe_allow_html=True)
        col_dl1, col_dl2, _ = st.columns([1, 1, 3])
        with col_dl1:
            st.download_button(
                label="⬇️ 텍스트 파일 다운로드",
                data=full_response,
                file_name=f"{report_title or 'report'}_초안.txt",
                mime="text/plain",
                use_container_width=True,
            )
        with col_dl2:
            st.download_button(
                label="⬇️ 마크다운 다운로드",
                data=full_response,
                file_name=f"{report_title or 'report'}_초안.md",
                mime="text/markdown",
                use_container_width=True,
            )
