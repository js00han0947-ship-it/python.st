# app.py -- 우리 반 성적 분석 대시보드 (화면)
import streamlit as st
import pandas as pd
import json
import os
import altair as alt
from utils import (total_score, average_score, to_grade, grade_to_gpa,
                   subject_average, subject_top, grade_distribution,
                   rank_list, pass_rate)

# 페이지 설정
st.set_page_config(page_title="성적 분석 대시보드", layout="wide")

# CSS 커스텀 스타일 인젝션 (프리미엄 UI/UX)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Noto+Sans+KR:wght@300;400;500;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Outfit', 'Noto Sans KR', sans-serif;
    }

    /* 요약 지표 카드 커스텀 스타일링 */
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 1.2rem;
        border-radius: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        transition: all 0.3s ease;
        text-align: center;
    }

    div[data-testid="metric-container"]:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        border-color: #6366f1;
    }

    [data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        background: linear-gradient(135deg, #4f46e5, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    [data-testid="stMetricLabel"] {
        font-size: 1rem !important;
        font-weight: 600 !important;
        color: #4b5563 !important;
    }

    /* 탭 헤더 스타일링 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #f1f5f9;
        padding: 8px;
        border-radius: 14px;
        margin-bottom: 20px;
    }

    .stTabs [data-baseweb="tab"] {
        height: 44px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 10px;
        color: #64748b;
        font-size: 15px;
        font-weight: 600;
        border: none;
        transition: all 0.2s ease;
        padding: 0 16px;
    }

    .stTabs [data-baseweb="tab"]:hover {
        background-color: rgba(255, 255, 255, 0.6);
        color: #0f172a;
    }

    .stTabs [aria-selected="true"] {
        background-color: #ffffff !important;
        color: #4f46e5 !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);
    }
</style>
""", unsafe_allow_html=True)

DB_FILE = "students.json"

# 학생 명단 영속성 관리 함수
def load_students():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    # 기본 샘플 데이터 리스트
    return [
        {"이름": "김민준", "국어": 92,  "영어": 85, "수학": 78},
        {"이름": "이서연", "국어": 88,  "영어": 90, "수학": 95},
        {"이름": "박도윤", "국어": 60,  "영어": 55, "수학": 72},
        {"이름": "최지우", "국어": 100, "영어": 80, "수학": 90},
        {"이름": "정하준", "국어": 45,  "영어": 60, "수학": 58},
    ]

def save_students(students_list):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(students_list, f, ensure_ascii=False, indent=4)

# 세션 상태에 학생 데이터 저장 (최초 실행 시 로드)
if "students" not in st.session_state:
    st.session_state.students = load_students()

students = st.session_state.students
SUBJECTS = ["국어", "영어", "수학"]

# 상단 배너 이미지 (로컬 파일 연동)
if os.path.exists("banner.png"):
    st.image("banner.png", use_container_width=True)
else:
    st.warning("배너 이미지를 불러올 수 없습니다. banner.png 파일 위치를 확인하세요.")

st.markdown("<h1 style='text-align: center; font-weight: 800; color: #1e1b4b; margin-top: 1rem;'>우리 반 성적 분석 대시보드</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #64748b; margin-bottom: 2rem;'>학생들의 시험 점수를 실시간으로 분석하고 관리할 수 있는 모니터링 시스템입니다.</p>", unsafe_allow_html=True)

# --- 상단 요약 지표 ---
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("응시 인원", f"{len(students)}명")
with col2:
    if students:
        avgs = [average_score(stu) for stu in students]
        overall = sum(avgs) / len(avgs)
    else:
        overall = 0.0
    st.metric("전체 평균", f"{overall:.2f}점")
with col3:
    st.metric("합격률", f"{pass_rate(students):.1f}%")

st.markdown("<div style='margin-bottom: 2rem;'></div>", unsafe_allow_html=True)

# 탭 설정
tab1, tab2, tab3, tab4 = st.tabs(["학생 입력", "학생별 성적표", "과목별 통계", "석차·학점 분포"])

# --- Tab 1 : 학생 입력 ---
with tab1:
    st.markdown("<h3 style='color: #1e293b;'>새로운 학생 정보 입력</h3>", unsafe_allow_html=True)
    with st.form("student_add_form", clear_on_submit=True):
        name = st.text_input("학생 이름", placeholder="이름을 입력하세요 (예: 홍길동)")
        kor = st.number_input("국어 점수", min_value=0, max_value=100, value=0, step=5)
        eng = st.number_input("영어 점수", min_value=0, max_value=100, value=0, step=5)
        mat = st.number_input("수학 점수", min_value=0, max_value=100, value=0, step=5)
        
        submitted = st.form_submit_button("성적 등록하기")
        if submitted:
            if not name.strip():
                st.error("학생 이름을 정확히 입력해주세요.")
            else:
                st.session_state.students.append({"이름": name.strip(), "국어": kor, "영어": eng, "수학": mat})
                save_students(st.session_state.students)
                st.success(f"🎉 {name} 학생의 성적이 성공적으로 등록되었습니다!")
                st.rerun()

    # 데이터 관리 옵션 (샘플 데이터 초기화)
    st.markdown("<hr style='border-top: 1px solid #e2e8f0; margin-top: 3rem;'>", unsafe_allow_html=True)
    st.markdown("<h4 style='color: #64748b;'>데이터 관리</h4>", unsafe_allow_html=True)
    if st.button("샘플 데이터로 초기화", help="기존 데이터를 삭제하고 초기 샘플 명단으로 복원합니다."):
        if os.path.exists(DB_FILE):
            try:
                os.remove(DB_FILE)
            except Exception:
                pass
        st.session_state.students = load_students()
        save_students(st.session_state.students)
        st.success("데이터가 초기 샘플 데이터로 복원되었습니다.")
        st.rerun()

# --- Tab 2 : 학생별 성적표 ---
with tab2:
    st.markdown("<h3 style='color: #1e293b;'>우리 반 성적표</h3>", unsafe_allow_html=True)
    if not students:
        st.info("현재 등록된 학생이 없습니다. '학생 입력' 탭에서 성적을 추가해 주세요.")
    else:
        table_data = []
        for stu in students:
            avg = average_score(stu)
            grade = to_grade(avg)
            table_data.append({
                "이름": stu["이름"],
                "국어": stu["국어"],
                "영어": stu["영어"],
                "수학": stu["수학"],
                "총점": total_score(stu),
                "평균": round(avg, 2),
                "학점": grade,
                "평점": grade_to_gpa(grade),
            })
        df = pd.DataFrame(table_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

# --- Tab 3 : 과목별 통계 ---
with tab3:
    st.markdown("<h3 style='color: #1e293b;'>과목별 점수 요약</h3>", unsafe_allow_html=True)
    if not students:
        st.info("통계를 표시할 데이터가 없습니다.")
    else:
        # 과목별 요약 카드
        cols = st.columns(3)
        for i, subject in enumerate(SUBJECTS):
            with cols[i]:
                avg = subject_average(students, subject)
                top = subject_top(students, subject)
                st.markdown(f"""
                <div style="background-color: #f8fafc; border: 1px solid #e2e8f0; padding: 1.2rem; border-radius: 12px; text-align: center; margin-bottom: 1rem;">
                    <h4 style="color: #4f46e5; margin: 0 0 0.5rem 0; font-size: 1.2rem; font-weight: 700;">{subject}</h4>
                    <p style="margin: 4px 0; font-size: 1rem; color: #334155;"><b>전체 평균:</b> {avg:.2f}점</p>
                    <p style="margin: 4px 0; font-size: 1rem; color: #334155;"><b>최고 점수:</b> {top}점</p>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<div style='margin-bottom: 2rem;'></div>", unsafe_allow_html=True)
        st.subheader("📊 과목 평균 막대그래프")
        
        # 차트 데이터용 DataFrame 구성
        chart_data = pd.DataFrame([
            {"과목": subject, "평균": round(subject_average(students, subject), 2)}
            for subject in SUBJECTS
        ])
        
        # Altair를 사용한 막대그래프 (x축 레이블 회전 각도 0도 설정 및 디자인 개선)
        chart_sub = alt.Chart(chart_data).mark_bar(color='#4f46e5', cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
            x=alt.X("과목:N", axis=alt.Axis(labelAngle=0, labelFontSize=12, titleFontSize=13)),
            y=alt.Y("평균:Q", axis=alt.Axis(title="평균 점수"))
        ).properties(height=350)
        st.altair_chart(chart_sub, use_container_width=True)

# --- Tab 4 : 석차와 학점 분포 ---
with tab4:
    if not students:
        st.info("데이터를 입력해 주세요.")
    else:
        col_rank, col_dist = st.columns([1, 1])
        
        with col_rank:
            st.markdown("<h3 style='color: #1e293b;'>🥇 개인별 석차</h3>", unsafe_allow_html=True)
            ranked = rank_list(students)
            rank_table = []
            for rank, stu in enumerate(ranked, 1):
                avg = average_score(stu)
                rank_table.append({
                    "석차": f"{rank}등",
                    "이름": stu["이름"],
                    "총점": total_score(stu),
                    "평균": round(avg, 2),
                    "학점": to_grade(avg)
                })
            df_rank = pd.DataFrame(rank_table)
            st.dataframe(df_rank, use_container_width=True, hide_index=True)

        with col_dist:
            st.markdown("<h3 style='color: #1e293b;'>📈 학점 분포</h3>", unsafe_allow_html=True)
            dist = grade_distribution(students)
            dist_data = pd.DataFrame([
                {"학점": g, "인원": dist[g]} for g in ["A", "B", "C", "D", "F"]
            ])
            
            # Altair를 사용한 학점 분포 막대그래프 (x축 레이블 회전 각도 0도 설정 및 정렬 정적 정의)
            chart_dist = alt.Chart(dist_data).mark_bar(color='#818cf8', cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
                x=alt.X("학점:N", sort=["A", "B", "C", "D", "F"], axis=alt.Axis(labelAngle=0, labelFontSize=12, titleFontSize=13)),
                y=alt.Y("인원:Q", axis=alt.Axis(title="인원 수", tickMinStep=1))
            ).properties(height=350)
            st.altair_chart(chart_dist, use_container_width=True)
