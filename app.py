import streamlit as st
import numpy as np
import plotly.graph_objects as go
import time

# 페이지 기본 설정
st.set_page_config(page_title="Topological Steering Demo", layout="wide")

# 1. 리소스 캐싱: 수학적 논리 지형(매니폴드) 데이터 선행 생성
@st.cache_resource
def generate_topological_landscape():
    """5단 중첩 비선형 함수(B2)와 유사한 고차원 굴곡 지형을 생성합니다."""
    x = np.linspace(-4, 4, 100)
    y = np.linspace(-4, 4, 100)
    X, Y = np.meshgrid(x, y)
    
    # Swish 및 GeLU 중첩 효과를 모사한 복잡한 굴곡(Fractal Terrain) 수식
    Z = np.sin(X) * np.cos(Y) + 0.5 * np.sin(2*X) * np.sin(2*Y)
    # 특정 위치에 강제로 구멍(Hole/화분 모양의 분지) 생성
    # [0.5, 0.5] -> 정답 구멍 (Fact Hole)
    # [-1.5, -1.5] -> 환각 구멍 (Hallucination Hole)
    Z -= 1.5 * np.exp(-((X-1.0)**2 + (Y-1.0)**2)/0.3)  # 정답 구멍
    Z -= 2.0 * np.exp(-((X+1.5)**2 + (Y+1.5)**2)/0.4)  # 환각 구멍
    return X, Y, Z

X, Y, Z = generate_topological_landscape()

# UI 타이틀 및 설명
st.title("🛡️ 위상수학적 활성화 제어 (Topological Steering) 시뮬레이터")
st.markdown("""
본 대시보드는 **2025년 5/6월 출원된 특허** 메커니즘을 시각적으로 증명하기 위한 PoC(Proof of Concept) 앱입니다.
LLM 내부의 중첩 비선형 활성화 함수가 만드는 초복잡 지형에서, **외력(Steering Vector)을 가해 연산 흐름을 강제로 특정 결론(구멍)으로 밀어 넣는 과정**을 보여줍니다.
""")
st.write("---")

# 2. 사이드바 제어 패널 (유저 인터랙션)
st.sidebar.header("🎛️ 특허 매개변수 제어 (Intervention)")

steering_mode = st.sidebar.radio(
    "1. 목표 결론 구멍(Target Hole) 설정",
    ["사실 기반 정답 구멍 (Fact Hole)", "우회/환각 구멍 (Hallucination)"]
)

steering_strength = st.sidebar.slider(
    "2. 강제 개입 세기 (Steering Strength $c$)",
    min_value=0.0, max_value=4.0, value=1.5, step=0.1
)

noise_level = st.sidebar.slider(
    "3. 연산 노이즈 수준 (LLM 난이도)",
    min_value=0.1, max_value=1.0, value=0.4, step=0.1
)

# 목표 좌표 설정
if steering_mode == "사실 기반 정답 구멍 (Fact Hole)":
    target_x, target_y = 1.0, 1.0
    target_color = "Green"
else:
    target_x, target_y = -1.5, -1.5
    target_color = "Red"

# 3. 메인 화면 - 실행 버튼
st.subheader("🚀 프롬프트 입력 및 추론 제어")
user_prompt = st.text_input("테스트할 질문을 입력하세요:", "대한민국의 수도는 어디인가요?")

if st.button("위상적 궤도 제어 추론 시작"):
    
    # 레이아웃 분할 (왼쪽: 3D 지형 트래킹, 오른쪽: 텍스트 및 로그 출력)
    col1, col2 = st.columns([2, 1])
    
    with col1:
        chart_placeholder = st.empty()
    with col2:
        st.write("### 📝 실시간 토큰 생성 및 로그")
        text_placeholder = st.empty()
        log_placeholder = st.empty()
    
    # 초기 시작점 (연산 시작 위치 - 약간의 무작위성)
    current_x, current_y = -0.5, 0.5
    path_x, path_y, path_z = [current_x], [current_y], [Z[50, 50]]
    
    generated_text = ""
    words_pool = ["대한", "민국의 ", "수도는 ", "서울", "이며, ", "행정 ", "중심지", "입니다."] if steering_mode == "사실 기반 정답 구멍 (Fact Hole)" else ["우주", "비행선이 ", "조선시대", "한양에 ", "불시착", "하여 ", "설립", "되었습니다. (환각)"]

    # 실시간 연산 흐름 시뮬레이션 루프 (10단계 레이어 통과 모사)
    for step in range(len(words_pool)):
        time.sleep(0.4) # 실시간 스트리밍 시각 효과
        
        # [특허 로직 핵심 수식 구현]
        # 1) 기본 이동 지향성 (목표 구멍으로 향하는 벡터 방향 계산)
        dir_x = target_x - current_x
        dir_y = target_y - current_y
        
        # 2) 무작위 노이즈 (B2 함수의 중첩 출렁임 모사)
        noise_x = np.random.randn() * noise_level
        noise_y = np.random.randn() * noise_level
        
        # 3) 최종 궤도 수정 수식: 기존 위치 + 노이즈 + (강제성 * 스티어링 방향)
        # X_steered = X_current + Noise + c * V_steer
        current_x += noise_x + (steering_strength * 0.2 * dir_x)
        current_y += noise_y + (steering_strength * 0.2 * dir_y)
        
        # 경계값 제한
        current_x = np.clip(current_x, -4, 4)
        current_y = np.clip(current_y, -4, 4)
        
        # 현재 위치의 높이(Z값) 근사 계산
        xi = np.abs(X[0] - current_x).argmin()
        yi = np.abs(Y[:, 0] - current_y).argmin()
        current_z = Z[yi, xi]
        
        # 경로 저장
        path_x.append(current_x)
        path_y.append(current_y)
        path_z.append(current_z)
        
        # 텍스트 출력 업데이트
        generated_text += words_pool[step]
        text_placeholder.code(f"Output: {generated_text}", language="markdown")
        log_placeholder.markdown(f"""
        * **현재 레이어 단계:** {step + 1} / {len(words_pool)}
        * **연산 공 좌표:** $({current_x:.2f}, {current_y:.2f})$
        * **스티어링 강도 주입:** {steering_strength}
        """)
        
        # 4. 프론트엔드 오프로딩 시각화 (Plotly 3D 서피스 + 궤도 동적 드로잉)
        fig = go.Figure(data=[
            # 3D 논리 지형 매니폴드
            go.Surface(z=Z, x=X, y=Y, colorscale='Viridis', opacity=0.7, showscale=False),
            
            # 목표 구멍 표시 (Fact 또는 Hallucination)
            go.Scatter3d(x=[target_x], y=[target_y], z=[Z[yi, xi]-0.5], 
                         mode='markers', marker=dict(size=12, color=target_color, symbol='diamond'),
                         name='목표 논리 구멍'),
            
            # 실시간 연산 흐름 궤도선
            go.Scatter3d(x=path_x, y=path_y, z=path_z, 
                         mode='lines+markers', line=dict(color='white', width=6), 
                         marker=dict(size=5, color='orange'), name='연산 흐름 (궤도)')
        ])
        
        # 차트 레이아웃 최적화
        fig.update_layout(
            scene=dict(
                xaxis_title='X 차원 (개념 공간)',
                yaxis_title='Y 차원 (컨텍스트)',
                zaxis_title='Z 에너지 (비선형 활성화 값)',
                aspectratio=dict(x=1, y=1, z=0.6)
            ),
            margin=dict(l=0, r=0, b=0, t=0),
            legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
        )
        
        # 차트 갱신 (벽면 크기에 맞게 자동으로 차트가 그려짐)
        chart_placeholder.plotly_chart(fig, use_container_width=True)
        
    st.success(f"🎯 [제어 완료] 연산 흐름이 강제 수식에 의해 안전하게 '{steering_mode}'으로 안착되었습니다.")
