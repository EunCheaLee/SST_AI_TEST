<h1>SST AI – Game &amp; Test API Module</h1>

<p>
본 레포지토리는 <strong>새싹톡(SST Talk) 프로젝트</strong>의 기능 중
<strong>게임(Game)</strong>과 <strong>학습 테스트(Test)</strong> 기능을
<strong>독립적인 API 서버 형태로 분리</strong>한 모듈입니다.
</p>

<p>
메인 서비스와 분리하여 기능 단위 검증, API 설계 실험,
추후 MSA 구조 확장을 고려한 백엔드 구성입니다.
</p>

<hr/>

<h2>📌 프로젝트 목적</h2>
<ul>
  <li>게임 및 테스트 기능의 API 단위 분리</li>
  <li>메인 서비스와의 결합도 최소화</li>
  <li>연령 기반 학습 콘텐츠 제공 로직 검증</li>
  <li>추후 새싹톡 메인 서버와 연동 가능한 구조 유지</li>
</ul>

<hr/>

<h2>🏗️ 프로젝트 구조</h2>

<pre><code>
251106/
├── app/
│   ├── routes/
│   │   ├── games/
│   │   │   └── sentence_puzzle.py
│   │   ├── tests/
│   │   │   ├── reading.py
│   │   │   └── vocabulary.py
│   │   └── __init__.py
│   └── __init__.py
│
├── Game/
│   ├── sentence_puzzle_game.py
│   └── data/
│
├── Test/
│   ├── data/
│   │   ├── labeled_fairytale.json
│   │   └── vocabulary_with_age.csv
│   └── __init__.py
│
└── .env
</code></pre>

<hr/>

<h2>⚙️ 기술 스택</h2>
<ul>
  <li>Python 3.11</li>
  <li>FastAPI</li>
  <li>Pydantic</li>
  <li>파일 기반 데이터 로딩 구조 (DB 미사용)</li>
</ul>

<hr/>

<h2>🎮 Game API</h2>

<h3>문장 퍼즐 게임</h3>

<p><strong>Endpoint</strong></p>
<pre><code>POST /puzzle/generate</code></pre>

<p><strong>Request Body</strong></p>
<pre><code class="language-json">
{
  "age": 7
}
</code></pre>

<p><strong>기능 설명</strong></p>
<ul>
  <li>사용자의 연령(age)을 기준으로</li>
  <li>연령대에 적합한 문장 퍼즐을 생성</li>
  <li>DB 없이 파일 기반 데이터로 동작</li>
</ul>

<p><strong>구현 특징</strong></p>
<ul>
  <li>게임 로직과 API 레이어 분리</li>
  <li>추후 DB / 캐시 연동을 고려한 구조</li>
</ul>

<hr/>

<h2>📝 Test API</h2>

<h3>1. Reading Test</h3>
<ul>
  <li>동화 텍스트 기반 읽기 평가</li>
  <li>연령별 난이도 분기 가능</li>
</ul>

<h3>2. Vocabulary Test</h3>
<ul>
  <li>CSV 기반 어휘 데이터 활용</li>
  <li>연령에 따른 단어 목록 제공</li>
</ul>

<p>
모든 테스트 API는 파일 기반 데이터 로딩 구조로 구현되어 있으며,
추후 DB 연동을 고려해 도메인 로직과 API가 분리되어 있습니다.
</p>

<hr/>

<h2>🔌 설계 특징</h2>
<ul>
  <li><strong>API / 도메인 로직 분리</strong>
    <ul>
      <li>app/routes : API 엔드포인트</li>
      <li>Game, Test : 순수 비즈니스 로직</li>
    </ul>
  </li>
  <li><strong>DB 비의존 구조</strong> – 초기 검증 및 테스트 목적</li>
  <li><strong>MSA 확장 고려</strong> – 독립 배포 가능</li>
</ul>

<hr/>

<h2>🚀 실행 방법 (예시)</h2>

<pre><code>
pip install fastapi uvicorn
uvicorn app.main:app --reload
</code></pre>

<p>
본 레포지토리는 <strong>기능 분리 및 구조 검증 목적</strong>으로
통합 실행 엔트리 포인트는 생략된 상태입니다.
</p>

<hr/>

<h2>📌 향후 확장 계획</h2>
<ul>
  <li>DB 연동 (사용자 이력, 점수 저장)</li>
  <li>메인 새싹톡 서버와 API 연동</li>
  <li>캐싱 적용을 통한 응답 성능 개선</li>
  <li>게임 / 테스트 공통 스키마 정리</li>
</ul>

<hr/>

<h2>📎 비고</h2>
<p>
본 저장소는 <strong>새싹톡 프로젝트의 일부 기능을 분리한 백업 및 실험용 코드</strong>입니다.<br/>
실제 서비스 배포용이 아닌 <strong>설계 및 API 구조 검증 목적</strong>으로 관리됩니다.
</p>
