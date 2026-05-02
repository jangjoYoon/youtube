import os
import pickle
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# YouTube Data API의 업로드 필요 권한
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

def get_authenticated_service():
    """OAuth 2.0 흐름을 통한 YouTube API 인증"""
    creds = None
    # 임시 저장된 OAuth 토큰이 있으면 로드
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
            
    # 유효한 토큰이 없거나 만료되었으면 새로 인증
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('client_secrets.json'):
                print("❌ 에러: 'client_secrets.json' 파일이 필요합니다.")
                print("Google Cloud Console에서 YouTube Data API v3를 활성화하고 OAuth 2.0 클라이언트 ID를 다운로드 하세요.")
                exit(1)
            
            flow = InstalledAppFlow.from_client_secrets_file('client_secrets.json', SCOPES)
            # 로컬 웹 서버를 열어 권한 동의를 받음
            creds = flow.run_local_server(port=0)
            
        # 다음 실행을 위해 토큰 저장
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
            
    return build('youtube', 'v3', credentials=creds)

def upload_video(youtube, file_path, title, description, tags, privacy_status='private'):
    """비디오를 YouTube에 업로드합니다."""
    print(f"🎬 YouTube 업로드 준비 중: {file_path}")
    
    body = {
        'snippet': {
            'title': title,
            'description': description,
            'tags': tags,
            'categoryId': '22' # 22: People & Blogs (상황에 맞게 변경)
        },
        'status': {
            'privacyStatus': privacy_status, # 'private', 'unlisted', 'public'
            'selfDeclaredMadeForKids': False
        }
    }
    
    media = MediaFileUpload(file_path, chunksize=-1, resumable=True, mimetype='video/*')
    
    request = youtube.videos().insert(
        part=','.join(body.keys()),
        body=body,
        media_body=media
    )
    
    response = None
    print(f"🚀 업로드 진행 중...")
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"업로드 상태: {int(status.progress() * 100)}%")
            
    print(f"✅ 업로드 완료! 영상 ID: {response.get('id')}")
    print(f"🔗 영상 링크: https://youtu.be/{response.get('id')}")
    return response

if __name__ == '__main__':
    print("🤖 영식(Young-sik) 에이전트: YouTube Auto Uploader 모듈 테스트 준비")
    # 주석을 해제하여 테스트를 진행해 볼 수 있습니다.
    
    # youtube = get_authenticated_service()
    # test_video = "result.mp4"
    # if os.path.exists(test_video):
    #     upload_video(youtube, test_video, 
    #         title="[자동 생성] 에이전트 영식의 첫 테스트 영상 🚀", 
    #         description="영식(Young-sik) 에이전트가 자동 생성하여 업로드한 비공개 테스트 영상입니다.", 
    #         tags=["AI", "Agent", "Auto"], 
    #         privacy_status="private")
    # else:
    #     print(f"📁 테스트 업로드용 영상({test_video}) 파일이 존재하지 않습니다.")
