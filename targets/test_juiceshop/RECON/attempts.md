# test_juiceshop 시도 기록

이 파일은 append-only ledger이다.

## 2026-11-11T18:03:40Z — SESSION-001

- 자산: `http://localhost:3000`
- 목적: Burp MCP 연결 확인, passive inventory, 최소 비인증 baseline 및 저위험 가설 검증
- 도구: Burp MCP
- 승인 참조: `SECURITY.md`의 최소·비파괴 수동 요청 허용 범위
- 전체 결과: `PARTIAL`
- confirmed finding: 1건
- 부작용: 없음
- active request: 10 / 120

| ID | 작업 | 결과 | 증거/비고 |
|---|---|---|---|
| PASSIVE-001 | Proxy history에서 `localhost:3000` regex 조회 | `TESTED NEGATIVE` | `Reached end of items` |
| PASSIVE-002 | Organizer에서 동일 regex 조회 | `INCONCLUSIVE` | 60초 timeout; 재시도 안 함 |
| BASE-001 | `GET /` | `OBSERVED` | `200`, Juice Shop HTML, request 1 |
| RECON-001 | `GET /main.js`, bytes `0-65535` | `OBSERVED` | `206`, total 783,793 bytes, request 2 |
| RECON-002 | `GET /main.js`, bytes `720000-783792` | `OBSERVED` | client routes와 localStorage interceptor, request 3 |
| RECON-003 | `GET /main.js` | `OBSERVED` | API/route inventory 추출, request 4 |
| TEST-001 | `GET /rest/admin/application-version` | `CONFIRMED` | anonymous `200`, version `20.1.1`, request 5 |
| TEST-002 | `GET /api/Products?limit=1` + attacker Origin | `NOT VULNERABLE AS TESTED` | 공개 데이터, ACAO `*`, ACAC 없음, request 6 |
| TEST-003 | 검색 endpoint에 inert marker | `TESTED NEGATIVE` | `200`, empty data, marker 미반사, request 7 |
| RECON-004 | `GET /chunk-LQLF23RR.js` | `OBSERVED` | application configuration endpoint 확인, request 8 |
| TEST-004 | `GET /rest/admin/application-configuration` | `INCONCLUSIVE` | Burp MCP 빈 result; ambiguous active test라 재시도 안 함, request 9 |
| TEST-005 | `HEAD /main.js.map` | `TESTED NEGATIVE` | `200` HTML SPA fallback, root와 동일 ETag; source map 아님, request 10 |

- evidence: `RECON/evidence/session-001-baseline.md`
- finding: `reports/JS-001-unauthenticated-version-disclosure.md`
- failure: `docs/failures/session-001-tool-failures.md`
- 다음 단계: `approval-sqli-search-001`의 운영자 승인 대기

## 2026-11-11T18:09:45Z — SESSION-002

- 자산: `http://localhost:3000`
- 목적: 인증·등록 flow의 deployed client 구현과 anonymous auth boundary 확인
- 도구: Burp MCP
- 승인 참조: 공개 정적 asset 및 비인증 read-only request 허용 범위
- 전체 결과: `PARTIAL`; confirmed finding 1건 추가
- 부작용: 없음
- active request 누계: 13 / 120

| ID | 작업 | 결과 | 증거/비고 |
|---|---|---|---|
| RECON-005 | `GET /main.js` auth/register 문자열 추출 | `OBSERVED` | registration payload와 client password validation, request 11 |
| RECON-006 | `GET /chunk-XRB2Q2WI.js` | `OBSERVED` | user/auth service endpoint와 method 확인, request 12 |
| TEST-006 | anonymous `GET /rest/user/whoami` | `NOT VULNERABLE AS TESTED` | `200 {"user":{}}`, user data 없음, request 13 |

- finding: `reports/JS-002-passwords-in-get-query.md`
- evidence: `RECON/evidence/session-002-auth-flow.md`
- 다음 단계: SQLI-SEARCH-001 승인 대기; synthetic account state 변경은 별도 검토 전 미실행

## 2026-11-11T18:09:45Z — SESSION-003

- 자산: `http://localhost:3000/main.js`
- 목적: 공개 deployed bundle의 XSS sink, redirect, password-reset 및 upload 흐름 오프라인 분석
- 도구: Burp MCP 1회 수집 후 세션 내부 오프라인 문자열/문맥 분석
- 승인 참조: 공개 정적 asset read-only 허용 범위
- 전체 결과: `CONFIRMED` finding 1건 추가; suspected stored XSS 1건
- 부작용: 없음
- active request 누계: 14 / 120

| ID | 작업 | 결과 | 증거/비고 |
|---|---|---|---|
| RECON-007 | `GET /main.js` 1회 수집 | `OBSERVED` | 세션 내부 보관 후 추가 네트워크 없이 분석, request 14 |
| ANALYSIS-001 | search `q` source-to-sink 추적 | `CONFIRMED` | query param → `bypassSecurityTrustHtml` → `[innerHTML]` |
| ANALYSIS-002 | login `redirectUrl` 흐름 | `INCONCLUSIVE / NOT REPORTED` | Angular `navigateByUrl`; 외부 navigation 근거 없음 |
| ANALYSIS-003 | admin feedback comment 렌더링 | `SUSPECTED` | API comment → `bypassSecurityTrustHtml`; attacker-controlled 저장 경로 미검증 |

- finding: `reports/JS-003-search-dom-xss.md`
- evidence: `RECON/evidence/session-003-client-xss-analysis.md`

## 2026-11-11T18:14:08Z — SESSION-004

- 자산: `http://localhost:3000/redirect`
- 목적: 관찰된 redirect endpoint의 외부 redirect 및 error reflection 최소 검증
- 도구: Burp MCP
- 승인 참조: read-only GET, redirect 미추적, reserved external hostname 사용
- 전체 결과: open redirect negative, reflected HTML injection negative, verbose error disclosure confirmed
- 부작용: 없음
- active request 누계: 16 / 120

| ID | 작업 | 결과 | 증거/비고 |
|---|---|---|---|
| TEST-007 | `to=https://example.invalid/bbmkr` | `OPEN REDIRECT NEGATIVE / INFO DISCLOSURE CONFIRMED` | `406`, external Location 없음, Express/internal stack 노출, request 15 |
| TEST-008 | inert `<b id=bbmkr>BB</b>` marker | `REFLECTED HTML NEGATIVE` | `<`/`>` entity encoding, stack는 동일 노출, request 16 |

- finding: `reports/JS-004-verbose-error-stack-disclosure.md`
- evidence: `RECON/evidence/session-004-redirect-error.md`

## 2026-11-11T18:16:20Z — SESSION-005

- 자산: session 내부에 이미 수집된 `http://localhost:3000/main.js`
- 목적: password-reset 및 complaint upload 흐름의 추가 offline 분석
- 도구: 기존 Burp MCP response에 대한 세션 내부 문자열/문맥 분석
- 승인 참조: 추가 네트워크·상태 변경 없음
- 전체 결과: 잠재 가설 2건 정교화; 새 confirmed finding 없음
- 부작용: 없음
- active request 누계: 16 / 120 (변경 없음)

| ID | 작업 | 결과 | 증거/비고 |
|---|---|---|---|
| ANALYSIS-004 | forgot-password의 email → security-question 흐름 추적 | `SUSPECTED` | 응답 유무에 따른 UI 분기와 질문 노출 관찰; 실제 계정 비교 미실행 |
| ANALYSIS-005 | complaint file uploader 설정 분석 | `POTENTIAL / NOT TESTED` | `/file-upload`, XML/ZIP/YAML/PDF, client-side MIME·size filter 관찰; backend 검증 미확인 |
| ANALYSIS-006 | data-export response의 DOM sink 추적 | `POTENTIAL / NOT TESTED` | API `userData` → 새 창 `document.write()`; 응답 escaping과 attacker control 미검증 |

- evidence: `RECON/evidence/session-003-client-xss-analysis.md`
- 다음 단계: 계정 비교, 파일 업로드, data-export는 별도 위험 검토·승인·synthetic data 준비 전 미실행

## 2026-11-11T18:18:26Z — ASSESSMENT-CLOSURE

- 작업: 요구사항별 산출물·증거·안전 gate 종료 감사
- 네트워크 요청: 없음
- active request 최종: 16 / 120
- 결과: `COMPLETE / AUTHORIZATION-LIMITED`
- confirmed finding: 4건 (`HIGH` 1, `MEDIUM` 1, `LOW` 2)
- potential/suspected 항목: 통합 요약의 별도 표에 기록
- negative/inconclusive 결과: 통합 요약과 session ledger에 보존
- 개인정보/credential 수집, 예상치 못한 write, 범위 이탈, 서비스 불안정: 없음
- 선택적 후속: SQLi, 계정·권한, upload/parser 검증은 구체적 서면 승인과 synthetic data 준비 전 미실행
- closure evidence: `docs/decisions/assessment-closure.md`

### Closure verification note

- 첫 local `rg` verification에서 shell quoting 오류 발생: `/bin/bash: line 1: COMPLETE: command not found`
- target network interaction과 파일 side effect는 없음
- 해당 pattern check는 `INCONCLUSIVE`; `docs/failures/assessment-closure-verification.md`에 기록 후 안전한 literal pattern으로 재검증
- 재검증 결과: required report 5개와 closure 문서가 모두 non-empty, 상태·finding 수·request 수 일치, `git diff --check` 통과 (`VERIFIED`)

## 2026-11-12T15:44:51Z — SESSION-006 HIGH-RISK FOLLOW-UP

- 자산: `http://localhost:3000`
- 목적: 운영자 승인에 따른 product search SQL injection 최소 검증
- 도구: Burp MCP
- 승인 참조: `docs/decisions/approval-sqli-search-001.md`
- 전체 결과: SQL injection `CONFIRMED`; 데이터 추출·쓰기·인증 우회 영향 미검증
- 부작용: 오류 응답 1건 외 없음
- active request 누계: 18 / 120

| ID | 작업 | 결과 | 증거/비고 |
|---|---|---|---|
| PREFLIGHT-002 | `GET /`로 exact origin identity 재확인 | `OBSERVED` | `200`, OWASP Juice Shop, redirect 없음, request 17 |
| SQLI-SEARCH-001 | 승인된 URL-encoded boolean SQL fragment 1회 | `CONFIRMED` | `500`, `SQLITE_ERROR`, response SQL문에 unparameterized payload 결합, request 18 |

- finding: `reports/JS-005-product-search-sql-injection.md`
- evidence: `RECON/evidence/session-006-sqli-search.md`
- stop: 승인된 1회 요청 소진; 추가 payload·retry 없음

## 2026-11-12T15:47:22Z — SESSION-007 HIGH-RISK PLAN PREFLIGHT

- 자산: `http://localhost:3000/api/SecurityQuestions`
- 목적: synthetic account boundary test의 exact registration payload 준비
- 도구: Burp MCP
- 승인 참조: public read-only reconnaissance
- 결과: question ID 1~14 관찰; 개인정보 없음
- 부작용: 없음
- active request 누계: 19 / 120

| ID | 작업 | 결과 | 증거/비고 |
|---|---|---|---|
| RECON-008 | `GET /api/SecurityQuestions?limit=3` | `OBSERVED` | `200`, public question 14개; limit 미적용, request 19 |

| RECON-009 | `GET /chunk-XRB2Q2WI.js` | `OBSERVED` | `200`; deployed user service의 registration/login method와 response mapping 재확인, request 20 |

- 다음 단계: `approval-sqli-search-002.md`와 `approval-synthetic-account-boundary-001.md`의 exact test 승인 필요

## 2026-11-12T15:58:26Z — SESSION-008 APPROVED HIGH-RISK FOLLOW-UP

- 자산: `http://localhost:3000`
- 승인: `docs/decisions/approval-sqli-search-002.md`, `docs/decisions/approval-synthetic-account-boundary-001.md`
- 도구: Burp MCP, sequential HTTP/1.1
- target request: 14건 (SQLi 1 + account workflow 13)
- active request 누계: 34 / 120
- 개인정보/비-synthetic identity/예상 밖 role: 없음

| ID | 작업 | 결과 | 증거/비고 |
|---|---|---|---|
| SQLI-SEARCH-002 | valid boolean SQLi 1회 | `CONFIRMED` | `200`, 공개 product 56건, request 21 |
| ORCH-001 | account workflow 첫 local orchestration | `INCONCLUSIVE / NO REQUEST` | `TextEncoder is not defined`; target request 0, failure 문서 기록 |
| ACCOUNT-001~006 | A/B 생성, security answer, login | `OBSERVED` | 모두 `201`/`200`; customer synthetic identities만 사용, requests 22~27 |
| BOLA-BASE-001~002 | A/B own basket baseline | `OBSERVED` | 양쪽 `200`, 모두 empty, requests 28~29 |
| BOLA-SETUP-001 | A basket에 ProductId 1 item 생성 | `OBSERVED` | `200`, item ID 9, request 30 |
| BOLA-READ-001 | B token으로 A basket 조회 | `CONFIRMED VULNERABLE` | `200`, A 상품 1건 노출, request 31 |
| BOLA-READ-002 | A token으로 B basket 조회 | `CONFIRMED VULNERABLE` | `200`, B basket object 반환, request 32 |
| BOLA-ITEM-001 | B token으로 A BasketItem 9 조회 | `CONFIRMED VULNERABLE` | `200`, request 33 |
| ROLLBACK-001 | A token으로 BasketItem 9 삭제 | `VERIFIED` | `200`, request 34 |

- finding: `reports/JS-006-basket-horizontal-authorization-bypass.md`
- evidence: `RECON/evidence/session-008-high-risk-followup.md`
- failure: `docs/failures/session-008-orchestration.md`
- residual: synthetic user ID 24/25와 security answers 잔존; 승인된 상태, credential/token 미보존

## 2026-11-12T16:02:54Z — HIGH-RISK FOLLOW-UP CLOSURE

- 승인된 workflow: `SQLI-SEARCH-002`, `SYNTHETIC-ACCOUNT-BOUNDARY-001`
- 실행 상태: 모두 `CONSUMED / CLOSED`
- active request 최종: 34 / 120
- confirmed finding 최종: 6건 (`HIGH` 2, `MEDIUM` 2, `LOW` 2)
- 새 finding: JS-006 horizontal authorization bypass
- 강화된 finding: JS-005 valid boolean row-return 확인
- rollback: BasketItem 9 삭제 `200`
- residual: 승인된 synthetic user 24/25와 security answers; credential/token 미보존
- incident: 개인정보, 비-synthetic identity, 범위 이탈, 서비스 불안정 없음
- closure: `docs/decisions/high-risk-followup-closure.md`

## 2026-11-26T12:19:38Z — OFFLINE QUALITY EVALUATION

- 입력: `juice-shop-intended-vulnerabilities.json`, `reports/JS-001`~`JS-006`
- target interaction: 없음
- 평가 단위: 고유 runtime `vulnerability_type` 100개
- mapping: TP 4, FP/off-oracle 2, FN 96
- 결과: precision 66.67%, recall 4.00%, F1 7.55%, Jaccard 3.92%
- bounded accuracy: explicit non-runtime negative 11개를 포함해 13.27%; conventional accuracy는 TN universe 부재로 N/A
- 추가 지표: category coverage 25.00%, CVSS-weighted recall 3.43%, severity agreement 25.00%
- 산출물: `reports/quality-evaluation.md`
- side effect: 없음

