import streamlit as st
import json
import os
from datetime import datetime, timedelta
import requests

# 페이지 설정
st.set_page_config(
    page_title="동아리 활동 관리",
    page_icon="📝",
    layout="wide"
)

# 데이터 파일 경로
DATA_FILE = "posts.json"

def check_internet_connection():
    """인터넷 연결 확인"""
    try:
        response = requests.get("https://www.google.com", timeout=3)
        return True
    except:
        return False

def load_posts():
    """저장된 글 불러오기"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                posts = json.load(f)
                return remove_expired_posts(posts)
        except:
            return []
    return []

def save_posts(posts):
    """글 저장하기"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)

def remove_expired_posts(posts):
    """일주일이 지난 글 자동 삭제"""
    now = datetime.now()
    valid_posts = []
    expired_removed = False

    for post in posts:
        timestamp = post.get('timestamp')
        if timestamp:
            try:
                post_time = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
                if now - post_time <= timedelta(days=7):
                    valid_posts.append(post)
                else:
                    expired_removed = True
            except ValueError:
                valid_posts.append(post)
        else:
            valid_posts.append(post)

    if expired_removed or len(valid_posts) != len(posts):
        save_posts(valid_posts)

    return valid_posts

def main():
    # 인터넷 연결 확인
    if not check_internet_connection():
        st.error("⚠️ 인터넷 연결이 안 되어 있습니다. 인터넷을 연결하세요.")
        st.stop()
    
    # 세션 상태 초기화
    if 'user_type' not in st.session_state:
        st.session_state.user_type = None
    
    # 메인 화면
    if st.session_state.user_type is None:
        st.title("📚 동아리 활동 관리")
        st.markdown("---")
        st.markdown("### 회원 또는 기장을 선택해주세요")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("👥 회원", use_container_width=True, type="primary"):
                st.session_state.user_type = "member"
                st.rerun()
        
        with col2:
            if st.button("✍️ 기장", use_container_width=True, type="primary"):
                st.session_state.user_type = "leader"
                st.rerun()
    
    # 회원 화면
    elif st.session_state.user_type == "member":
        st.title("👥 회원 화면")
        
        if st.button("← 뒤로가기"):
            st.session_state.user_type = None
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 📋 기장들이 작성한 글")
        
        posts = load_posts()
        
        if not posts:
            st.info("아직 작성된 글이 없습니다.")
        else:
            # 최신순으로 정렬
            posts_sorted = sorted(posts, key=lambda x: x.get('timestamp', ''), reverse=True)
            
            for idx, post in enumerate(posts_sorted, 1):
                with st.container():
                    st.markdown(f"#### 📌 글 {idx}")
                    st.markdown(f"**작성자:** {post.get('leader', '알 수 없음')}")
                    st.markdown(f"**작성일시:** {post.get('timestamp', '알 수 없음')}")
                    st.markdown("**내용:**")
                    st.markdown(post.get('content', ''))
                    st.markdown("---")
    
    # 기장 화면
    elif st.session_state.user_type == "leader":
        st.title("✍️ 기장 화면")
        
        if st.button("← 뒤로가기"):
            st.session_state.user_type = None
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 글 작성하기")
        
        # 기장 선택
        leaders = ["기장1", "기장2", "기장3", "기장4", "기장5"]
        selected_leader = st.selectbox("기장을 선택하세요", leaders, key="leader_select")
        
        # 글 내용 입력
        content = st.text_area(
            "글 내용을 입력하세요",
            height=200,
            placeholder="동아리 시간, 활동, 방법에 대한 내용을 작성해주세요.",
            key="content_input"
        )
        
        # 게시하기 버튼
        if st.button("📝 게시하기", type="primary", use_container_width=True):
            if content.strip():
                posts = load_posts()
                
                new_post = {
                    "leader": selected_leader,
                    "content": content,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                posts.append(new_post)
                save_posts(posts)
                
                st.success("✅ 글이 성공적으로 게시되었습니다!")
                st.session_state.content_input = ""  # 입력창 초기화
                st.rerun()
            else:
                st.warning("⚠️ 내용을 입력해주세요.")

if __name__ == "__main__":
    main()

