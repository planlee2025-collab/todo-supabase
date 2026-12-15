# 내 일상 Todo 앱

카테고리와 우선순위로 하루 일과를 관리하는 Todo 앱.  
로컬 SQLite → Supabase 클라우드 DB 전환 과정을 담았습니다.

## 기능
- 할 일 추가 / 완료 표시 / 삭제 (CRUD)
- 우선순위: 높음(빨강) / 중간(노랑) / 낮음(초록)
- 카테고리: AI교육 / 취업준비 / 면접준비 / 자격증 / 집안일 / 운동 / 기타
- 카테고리 필터링
- 껐다 켜도 데이터가 남음 (DB 저장)

## 실행 방법

### 1단계 — 로컬 SQLite 버전

```bash
pip install flask
python app.py
```
브라우저에서 `http://localhost:5000` 열기

### 2단계 — Supabase 클라우드 버전

1. [supabase.com](https://supabase.com) 가입 후 새 프로젝트 생성
2. Supabase SQL 에디터에서 아래 SQL 실행:

```sql
CREATE TABLE todos (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  title TEXT NOT NULL,
  done BOOLEAN DEFAULT FALSE,
  priority TEXT DEFAULT '중간',
  category TEXT DEFAULT '기타',
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS 활성화 (Row Level Security)
ALTER TABLE todos ENABLE ROW LEVEL SECURITY;

-- 모든 요청 허용 정책 (인증 없는 버전)
CREATE POLICY "allow_all" ON todos FOR ALL USING (true) WITH CHECK (true);
```

3. `.env.example`을 `.env`로 복사 후 키 입력:

```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-public-key
```

4. 실행:

```bash
pip install flask supabase python-dotenv
python app_supabase.py
```

## 작동 화면

<!-- 로컬 DB 화면 캡처 -->
![로컬 SQLite 버전](screenshots/local.png)

<!-- Supabase 버전 화면 캡처 -->
![Supabase 버전](screenshots/supabase.png)

## 파일 구조

```
├── app.py            # 로컬 SQLite 백엔드
├── app_supabase.py   # Supabase 클라우드 백엔드
├── templates/
│   └── index.html    # 프론트엔드 (백엔드 API만 호출)
├── PRD.md            # 기획서
├── .env.example      # 환경변수 예시 (키 없음)
├── .gitignore        # todo.db, .env 제외
└── requirements.txt
```

## Supabase RLS 확인

Supabase 대시보드 → Table Editor → todos 테이블 → RLS 탭에서  
`allow_all` 정책이 활성화된 화면을 캡처했습니다.  
(screenshots/rls.png 참고)
