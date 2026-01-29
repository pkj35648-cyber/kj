# AI 뉴스 검색 챗봇

Gemini AI를 활용하여 키워드 관련 뉴스를 검색하고 요약해주는 웹 챗봇입니다.

## 기능

- 키워드 기반 실시간 뉴스 검색 (구글 뉴스)
- Gemini AI를 통한 개별 뉴스 요약
- AI 종합 트렌드 분석
- 모던한 챗봇 UI

## 로컬 실행 방법

### 1. Gemini API 키 발급

[Google AI Studio](https://aistudio.google.com/app/apikey)에서 API 키를 발급받으세요.

### 2. 환경 변수 설정

```bash
# .env 파일 생성
cp .env.example .env

# .env 파일을 열어 API 키 입력
GEMINI_API_KEY=your_api_key_here
```

### 3. 패키지 설치

```bash
pip install -r requirements.txt
```

### 4. 서버 실행

```bash
python app.py
```

### 5. 브라우저 접속

```
http://localhost:5000
```

## 배포 방법

### Render 배포 (추천)

1. [Render](https://render.com)에 가입
2. GitHub에 이 프로젝트 업로드
3. Render에서 "New Web Service" 선택
4. GitHub 저장소 연결
5. Environment Variables에 `GEMINI_API_KEY` 추가
6. 배포 완료!

### Railway 배포

1. [Railway](https://railway.app)에 가입
2. "New Project" → "Deploy from GitHub"
3. 저장소 선택
4. Variables에 `GEMINI_API_KEY` 추가
5. 자동 배포

### Vercel 배포

1. [Vercel](https://vercel.com)에 가입
2. "Import Project" → GitHub 저장소 선택
3. Environment Variables에 `GEMINI_API_KEY` 추가
4. 배포

### Heroku 배포

```bash
# Heroku CLI 로그인
heroku login

# 앱 생성
heroku create your-app-name

# 환경 변수 설정
heroku config:set GEMINI_API_KEY=your_api_key

# 배포
git push heroku main
```

## 프로젝트 구조

```
챗봇3/
├── app.py              # Flask 백엔드 + Gemini API
├── requirements.txt    # Python 패키지
├── .env.example        # 환경 변수 예시
├── .gitignore          # Git 제외 파일
├── Procfile            # Heroku/Render 실행 명령
├── render.yaml         # Render 배포 설정
├── vercel.json         # Vercel 배포 설정
├── README.md           # 설명서
└── templates/
    └── index.html      # 프론트엔드
```

## 기술 스택

- **Backend**: Python Flask
- **AI**: Google Gemini API
- **Frontend**: HTML5, CSS3, JavaScript
- **뉴스 소스**: 구글 뉴스 RSS

## 라이선스

MIT License
