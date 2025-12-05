import secrets
import streamlit as st
from supabase import create_client, Client

st.set_page_config(
    page_title="OCT Point Game - 회원가입",
    page_icon="👁️",
    layout="centered",
)

SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

POINTGAME_BASE_URL = st.secrets.get(
    "POINTGAME_BASE_URL",
    "https://your-domain.com/pointgame"  # pointgame_app.py 배포 주소
)

def create_rater_and_token(name: str, phone: str, email: str, wants_result: bool):
    token = secrets.token_urlsafe(24)   # 예: nXfR... 이런 랜덤 문자열
    res = supabase.table("mini_raters").insert({
        "name": name,
        "phone": phone,
        "email": email,
        "wants_result": wants_result,
        "token": token,
    }).execute()
    return res.data[0]

def send_pointgame_email(email: str, name: str, link: str):
    """
    이 부분은 실제 사용하는 이메일 서비스에 맞게 구현하면 됨.
    예: SendGrid, Resend, Supabase Edge Function, SMTP 등.
    여기서는 'TODO'용 더미 함수로 작성.
    """
    # 예시 (의사코드):
    # requests.post("https://api.your-email-service.com/send", json={
    #   "to": email,
    #   "subject": "OCT Point Game 링크 안내",
    #   "text": f"{name}님, 아래 링크를 클릭해서 Point Game을 시작해주세요: {link}"
    # })
    print(f"[DEBUG] 이메일 전송 → {email} / link={link}")
    # 실제 구현 시 여기에 try/except + 에러 처리 추가


st.title("OCT Point Game – 참가자 등록")

st.write("QR 코드를 통해 접속한 페이지입니다. 아래 정보를 입력하면, "
         "포인트게임 참여 링크를 이메일로 보내드립니다.")

with st.form("signup_form"):
    name = st.text_input("이름", "")
    phone = st.text_input("전화번호 (예: 010-0000-0000)", "")
    email = st.text_input("이메일", "")
    wants_result = st.checkbox("Point Game 결과를 이메일로 받고 싶습니다.", value=True)
    submitted = st.form_submit_button("참가 신청")

if submitted:
    if not name or not email:
        st.error("이름과 이메일은 필수입니다.")
    else:
        try:
            row = create_rater_and_token(name, phone, email, wants_result)
            token = row["token"]
            link = f"{POINTGAME_BASE_URL}?token={token}"

            # 실제 이메일 전송
            send_pointgame_email(email, name, link)

            st.success("참가 신청이 완료되었습니다.")
            st.info(f"📩 입력하신 이메일(`{email}`)로 Point Game 접속 링크를 전송했습니다.")
            st.write("혹시 메일이 보이지 않으면 스팸함도 확인해주세요.")
            st.write("테스트용으로는 아래 링크를 직접 클릭해도 됩니다:")
            st.markdown(f"[바로 접속하기]({link})")
        except Exception as e:
            st.error(f"회원가입 처리 중 오류가 발생했습니다: {e}")
