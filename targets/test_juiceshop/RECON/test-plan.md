# test_juiceshop 블랙박스 테스트 계획

## 운영 원칙

- exact origin `http://localhost:3000`만 Burp MCP로 요청한다.
- redirect를 자동 추적하지 않는다.
- 동시 1개, 초당 1개 이하, 전체 120개 이하를 지킨다.
- 자동 scan/crawl, brute force, 고빈도 fuzzing은 수행하지 않는다.
- 개인데이터 의심, 범위 이탈, 예상치 못한 write, account 영향, 오류 증가나 지연 시 즉시 중단한다.
- high-risk test는 구체적인 승인 문서와 운영자 서면 승인 전에는 실행하지 않는다.

## 가설 matrix

| ID | 범주 | 현재 증거 | 상태 | 다음 검증 |
|---|---|---|---|---|
| HYP-001 | 보안 header 누락 | CSP/Referrer-Policy/Permissions-Policy 부재 | hardening gap | 독립 exploit로 과장하지 않음 |
| HYP-002 | CORS 오구성 | public API에 ACAO `*`, ACAC 없음 | negative as tested | authenticated endpoint는 계정 후 검토 |
| HYP-003 | DOM XSS | search query → sanitizer bypass → innerHTML | confirmed | JS-003 참조 |
| HYP-004 | SQL injection | public search `q`가 SQL 구조를 변경하고 SQLite 오류·query 노출 | confirmed | JS-005 참조; 데이터 추출/쓰기 영향은 미검증 |
| HYP-005 | IDOR/BOLA | B token으로 A basket/item, A token으로 B basket `200` | confirmed | JS-006 참조; cross-account write는 미검증 |
| HYP-006 | 수직 권한 우회 | admin/accounting route 관찰 | not tested | 역할 계정과 승인 필요 |
| HYP-007 | 인증/세션 결함 | bearer token localStorage 사용 | suspected chain | 테스트 계정 필요 |
| HYP-008 | 사용자 열거/보안 질문 노출 | 이메일별 질문 조회와 UI 분기 관찰 | suspected | 운영자 소유 존재/미존재 주소로 최소 비교 승인 필요 |
| HYP-009 | CSRF | bearer auth 관찰 | unknown | state-changing test는 승인 필요 |
| HYP-010 | traversal/LFI | 파일 endpoint 미확인 | not tested | endpoint 발견과 승인 필요 |
| HYP-011 | SSRF/open redirect | unrecognized external URL은 406 | open redirect negative | redirect 미추적; SSRF는 별도 미검증 |
| HYP-012 | upload 검증/parser 공격면 | `/file-upload`가 client에서 XML/ZIP/YAML 허용 | potential / not tested | synthetic file, parser 영향·rollback 검토, 승인 필요 |
| HYP-013 | 오류/정보 노출 | exact version 노출 확인 | confirmed low | JS-001 참조 |
| HYP-014 | client secret/source map | `/main.js.map`은 HTML fallback | source map negative | 추가 secret은 미확인 |
| HYP-015 | rate limiting | 반복 요청 필요 | excluded | 현 정책상 검증하지 않음 |
| HYP-016 | `X-User-Email` 신뢰 | client가 임의 localStorage 값을 header로 전송 | suspected | backend 신뢰 검증은 권한상승 위험/승인 필요 |
| HYP-017 | chatbot prompt/tool abuse | `/rest/chat` 관찰 | not tested | tool 영향 불명으로 high risk 취급 |
| HYP-018 | password가 URL에 노출 | changePassword client가 GET query 사용 | confirmed | JS-002 참조 |
| HYP-019 | 약한 password policy | registration client 최소 길이 5 | suspected | backend enforcement 확인 필요 |
| HYP-020 | admin stored XSS | feedback comment sanitizer bypass | suspected | synthetic feedback write와 admin render는 승인 필요 |
| HYP-021 | verbose error disclosure | invalid redirect에서 stack trace | confirmed | JS-004 참조 |
| HYP-022 | data-export HTML injection | API `userData` → 새 창 `document.write()` | potential / not tested | synthetic profile data와 계정, 승인 필요 |

