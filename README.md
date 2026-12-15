# 내 일상 Todo 앱

카테고리와 우선순위로 하루 일과를 관리하는 주간 그리드 Todo 앱.  
로컬 SQLite → Supabase 클라우드 DB 전환 과정을 담았습니다.

## 기능
- 할 일 등록 한 번으로 매일 그리드에 표시
- 날짜별 완료 체크 (클릭 토글)
- 주간 단위 네비게이션 (이전/다음 주)
- 오늘 날짜 열 파란색 하이라이트
- 우선순위: 높음(빨강) / 중간(노랑) / 낮음(초록)
- 카테고리: AI교육 / 취업준비 / 면접준비 / 자격증 / 집안일 / 운동 / 기타
- 카테고리별 그룹 표시

## 작동 화면

### Supabase 클라우드 버전

![Supabase 버전 작동 화면](screenshots/supabase.jpg)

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
  priority TEXT DEFAULT '중간',
  category TEXT DEFAULT '기타',
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE completions (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  todo_id BIGINT NOT NULL REFERENCES todos(id) ON DELETE CASCADE,
  date TEXT NOT NULL,
  done BOOLEAN DEFAULT TRUE,
  UNIQUE(todo_id, date)
);

-- RLS 활성화 (Row Level Security)
ALTER TABLE todos ENABLE ROW LEVEL SECURITY;
ALTER TABLE completions ENABLE ROW LEVEL SECURITY;

-- 모든 요청 허용 정책 (인증 없는 버전)
CREATE POLICY "allow_all" ON todos FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "allow_all" ON completions FOR ALL USING (true) WITH CHECK (true);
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

## 파일 구조

```
├── app.py            # 로컬 SQLite 백엔드
├── app_supabase.py   # Supabase 클라우드 백엔드
├── templates/
│   └── index.html    # 프론트엔드 (백엔드 API만 호출)
├── screenshots/
│   └── supabase.jpg  # 작동 화면
├── PRD.md            # 기획서
├── .env.example      # 환경변수 예시 (키 없음)
├── .gitignore        # todo.db, .env 제외
└── requirements.txt
```

## Supabase RLS 확인

Supabase 대시보드에서 `todos` 테이블과 `completions` 테이블 모두 RLS(Row Level Security) 활성화,  
`allow_all` 정책으로 anon key를 통한 CRUD 허용.

## 보안 원칙

- DB 접속 코드는 백엔드(`app_supabase.py`)에만 위치
- Supabase 키는 `.env` 파일에 저장, `.gitignore`로 GitHub 업로드 차단
- 사용자 입력은 Supabase 클라이언트 파라미터화 처리 (SQL 인젝션 방지)
