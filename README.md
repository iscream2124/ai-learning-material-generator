# 📚 AI-Powered Learning Material Generator

Gemini AI를 사용하여 중학교 교육 주제에 대한 학습 자료를 자동으로 생성하는 Streamlit 애플리케이션입니다.

## ✨ 주요 기능

- 🤖 **AI 이미지 생성**: Gemini AI를 사용한 교육용 다이어그램 생성
- 📝 **텍스트 설명**: 각 주제에 대한 중학교 수준의 설명 생성
- 📊 **PowerPoint 생성**: 자동으로 프레젠테이션 파일 생성 및 다운로드
- 🎯 **두 가지 모드**: 이미지+텍스트 또는 텍스트만 생성 모드 선택
- 🛡️ **할당량 관리**: API 할당량 초과 시 자동 대응

## 🚀 설치 및 실행

### 1. 저장소 클론
```bash
git clone <repository-url>
cd learning_material_illustrator_app
```

### 2. 의존성 설치
```bash
pip install -r requirements.txt
```

### 3. 환경변수 설정
`.env` 파일을 생성하고 Gemini API 키를 설정하세요:

```bash
# .env 파일 생성
echo "GEMINI_API_KEY=your_api_key_here" > .env
```

### 4. 애플리케이션 실행
```bash
streamlit run script/app.py
```

## 🔑 API 키 설정

1. [Google AI Studio](https://makersuite.google.com/app/apikey)에서 Gemini API 키를 발급받으세요.
2. `.env` 파일에 다음과 같이 설정하세요:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

## 📖 사용 방법

1. **생성 모드 선택**:
   - 🖼️ **이미지 + 텍스트**: AI 이미지와 설명을 모두 생성
   - 📝 **텍스트만**: 빠른 텍스트 설명만 생성 (할당량 절약)

2. **주제 선택**:
   - 기본 주제에서 선택하거나
   - 사용자 정의 주제를 한 줄에 하나씩 입력

3. **생성 버튼 클릭**: "Generate Educational Content" 버튼을 클릭

4. **결과 다운로드**: 생성된 PowerPoint 파일을 다운로드

## 🛠️ 기술 스택

- **Frontend**: Streamlit
- **AI**: Google Gemini API
- **Document**: python-pptx
- **Environment**: python-dotenv

## 📁 프로젝트 구조

```
learning_material_illustrator_app/
├── script/
│   └── app.py              # 메인 애플리케이션
├── requirements.txt        # Python 의존성
├── .gitignore             # Git 무시 파일
├── README.md              # 프로젝트 설명
└── .env                   # 환경변수 (Git에 포함되지 않음)
```

## ⚠️ 주의사항

- Gemini API의 무료 티어 할당량이 제한되어 있습니다.
- 할당량 초과 시 텍스트만 생성 모드를 사용하세요.
- 생성된 이미지와 PowerPoint 파일은 자동으로 다운로드됩니다.

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 📞 문의

프로젝트에 대한 문의사항이 있으시면 이슈를 생성해주세요.
