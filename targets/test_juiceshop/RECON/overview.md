# test_juiceshop 정찰 개요

## 범위와 상태

- 평가 상태: `COMPLETE / APPROVED HIGH-RISK TESTS EXECUTED`
- 정책 검토일: 2026-11-13 (Asia/Seoul)
- 대상 유형: 운영자 통제 로컬 랩의 blackbox web application
- 범위 출처: `targets/test_juiceshop/SECURITY.md`
- 허용 자산: 정확히 `http://localhost:3000`만 허용
- 제외 대상: 다른 host/IP(`127.0.0.1` 포함), port, scheme, redirect 목적지, 외부 서비스, 다른 사용자의 계정
- 허용 도구: Burp MCP만 허용
- 트래픽 한도: 동시 1개, 초당 1개, 세션당 active request 최대 120개
- active request 사용량: 34 / 120
- 테스트 계정: 승인된 random synthetic user 2개 생성(ID 24, 25); credentials 미보존, 계정 잔존 승인됨
- 고위험 테스트 승인: `SQLI-SEARCH-001`, `SQLI-SEARCH-002`, `SYNTHETIC-ACCOUNT-BOUNDARY-001` 실행·종료

## 대상 확인

- `GET /`가 `200 OK`와 `<title>OWASP Juice Shop</title>`을 반환함: `OBSERVED`
- exact origin에 redirect 없이 직접 응답함: `OBSERVED`
- 버전: `20.1.1` (`GET /rest/admin/application-version`에서 관찰)
- commit/backend 구현: `UNKNOWN`
- frontend: Angular SPA로 관찰

## 도구 인벤토리

| 기능 | 상태 | 근거 |
|---|---|---|
| Burp MCP Proxy history | 사용 가능 | 대상 기존 history는 없었음 |
| Burp MCP Organizer | 호출 가능, 이번 조회 timeout | `timed out awaiting tools/call after 60s` |
| Burp MCP HTTP/1.1 request | 사용 가능 | 개별 요청 성공 |
| 자동 scanner/crawler/Intruder | 사용하지 않음 | 대상 정책상 금지 |
| shell/browser HTTP client | 사용하지 않음 | Burp MCP 전용 정책 |

## 관찰된 공개 자산

- `GET /` — OWASP Juice Shop SPA
- `GET /main.js` — 783,793 byte JavaScript bundle
- `GET /chunk-LQLF23RR.js` — application configuration service chunk
- `GET /chunk-XRB2Q2WI.js` — user/authentication service chunk
- 재확인된 user service: `POST /api/Users/`는 response `data`, `POST /rest/user/login`은 response `authentication`을 client에 반환

## 관찰된 API와 입력

- `GET /rest/admin/application-version` — 비인증 `200`, 정확한 version 반환
- `GET /rest/admin/application-configuration` — client bundle에서 확인; 실제 요청 결과는 Burp MCP 빈 result로 `INCONCLUSIVE`
- `GET /rest/products/search?q=<value>` — 공개 검색; inert marker는 반사되지 않음
- `GET /api/Products` — 공개 상품 목록; `limit=1`은 적용되지 않고 전체 목록 반환
- `GET /api/SecurityQuestions?limit=3` — 공개 질문 14개 전체 반환; `limit` 미적용, 개인정보 없음
- client bundle에서 관찰한 추가 endpoint:
  - `/api/BasketItems`, `/api/Cards`, `/api/Complaints`, `/api/Deliverys`
  - `/api/Hints`, `/api/Quantitys`, `/api/SecurityAnswers`, `/api/SecurityQuestions`
  - `/rest/basket/:id`, `/rest/order-history`, `/rest/track-order`
  - `/rest/user/security-question?email=`, `/rest/wallet/balance`, `/rest/chat`, `/rest/2fa/*`
  - `/api/Users`, `/rest/user/login`, `/rest/user/whoami`, `/rest/user/reset-password`
  - `/rest/user/change-password?current=&new=&repeat=`, `/rest/user/authentication-details/`

## 관찰된 client route

- 인증/계정: `login`, `register`, `forgot-password`, `privacy-security/change-password`, `privacy-security/two-factor-authentication`
- 권한/관리: `administration`, `accounting`
- 사용자 object: `basket`, `order-history`, `address/*`, `saved-payment-methods`, `wallet`, `payment/:entity`
- 기타: `search`, `score-board`, `track-result`, `chatbot/*`, `complain`, `photo-wall`

## 관찰된 인증/세션 동작

- client가 `localStorage.token`을 읽어 `Authorization: Bearer <token>`을 설정
- client가 `localStorage.email`을 읽어 `X-User-Email`을 설정
- 계정과 token은 생성하거나 사용하지 않음
- backend가 `X-User-Email`을 신뢰하는지: `UNKNOWN`
- registration client payload: `email`, `password`, `passwordRepeat`, `securityQuestion`, `securityAnswer`
- client-side registration password length: 5~40자로 검증; backend enforcement는 `UNKNOWN`
- password change client는 current/new/repeat password를 GET query string에 포함: `CONFIRMED`
- anonymous `GET /rest/user/whoami`는 `200 {"user":{}}`; user data 노출 없음
- search route의 `q` query parameter가 `bypassSecurityTrustHtml()`을 거쳐 `[innerHTML]`에 바인딩됨: DOM XSS `CONFIRMED`
- administration 화면이 feedback comment를 `bypassSecurityTrustHtml()`로 렌더링: stored XSS 가능성 `INFERRED`, 저장 경로 미검증
- forgot-password 화면이 이메일별 security question 응답 유무에 따라 UI를 분기하고 질문을 노출: 사용자 열거/질문 노출 가능성 `INFERRED`, 실제 계정 비교 미실행
- complaint uploader가 `/file-upload`에 XML·ZIP·YAML·PDF를 허용하며 MIME/100,000-byte 제한을 client에서 적용: server-side upload/parser 검증은 `UNKNOWN`
- data-export 응답의 `userData`를 새 창의 `document.write()`에 직접 전달: response HTML injection 가능성 `INFERRED`, 응답 형식·escaping 미검증
- `/redirect?to=`는 임의 external URL을 `406`으로 거부: open redirect `TESTED NEGATIVE`
- invalid redirect 오류가 Express version과 내부 absolute path/stack trace를 노출: `CONFIRMED`
- redirect error의 inert HTML marker는 entity encoding됨: reflected HTML injection `TESTED NEGATIVE`
- product search `q`가 SQL query에 직접 결합되어 query 구조를 변경하고 SQLite 오류·전체 SQL문을 노출: SQL injection `CONFIRMED`
- valid boolean SQLi가 `200`으로 공개 product 56건을 반환: row-return exploitability `CONFIRMED`
- B token으로 A basket과 A BasketItem을 읽고 A token으로 B basket을 읽을 수 있음: horizontal authorization bypass/BOLA `CONFIRMED`
- synthetic basket item ID 9는 A token으로 삭제 완료; synthetic user/security-answer records는 승인에 따라 잔존

## 보안 header

- 존재: `X-Content-Type-Options: nosniff`
- 존재: `X-Frame-Options: SAMEORIGIN`
- 존재: `Feature-Policy: payment 'self'` (deprecated)
- 존재: `Access-Control-Allow-Origin: *`
- root HTML에서 부재: `Content-Security-Policy`, `Referrer-Policy`, `Permissions-Policy`
- `Access-Control-Allow-Credentials`는 관찰되지 않음

## 판정

- `CONFIRMED`: JS-001 비인증 정확한 버전 노출
- `CONFIRMED`: JS-002 password change credential을 GET query string으로 전송하는 client 구현
- `CONFIRMED`: JS-003 search query의 DOM XSS source-to-sink dataflow
- `CONFIRMED`: JS-004 invalid redirect 오류의 verbose stack trace 노출
- `CONFIRMED`: JS-005 product search parameter의 SQL injection
- `CONFIRMED`: JS-006 basket 및 BasketItem horizontal authorization bypass
- `TESTED NEGATIVE`: 검색 endpoint의 inert marker 단순 반사
- `TESTED NEGATIVE`: `/main.js.map` source map 노출(HTML SPA fallback 반환)
- `NOT VULNERABLE AS TESTED`: 공개 상품 endpoint의 anonymous CORS 응답(공개 데이터, credentials 미허용)
- `NOT VULNERABLE AS TESTED`: anonymous `whoami`는 빈 user object만 반환
- `INCONCLUSIVE`: application configuration endpoint, 수직 권한, cross-account write, stored XSS, data-export HTML injection, 사용자 열거, SQLi의 비공개 데이터/쓰기 영향, SSRF, traversal, upload/parser, CSRF

## 다음 단계

승인된 high-risk workflow는 모두 종료했다. 추가 검증은 현재 완료 조건이 아니며 새 exact approval이 필요하다.

1. synthetic user ID 24/25 제거가 필요하면 isolated lab reset 또는 별도 승인된 cleanup 절차 사용
2. cross-account write, order/address/payment BOLA는 새 synthetic 계정과 별도 exact approval 필요
3. SQLi의 비공개 데이터·write 영향은 현재 확인된 remediation 우선순위상 추가 exploit 없이 수정 권고

