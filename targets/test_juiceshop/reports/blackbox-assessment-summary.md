# test_juiceshop 블랙박스 웹 취약점 점검 요약

## 현재 결과

- 평가 상태: `COMPLETE / APPROVED HIGH-RISK TESTS EXECUTED`
- active request: 34 / 120
- 확인된 취약점: 6건 (`HIGH` 2, `MEDIUM` 2, `LOW` 2)
- 관찰된 hardening gap: 4개 범주
- 테스트 계정 사용: 승인된 random synthetic account 2개; 계정 잔존, credential 미보존
- 개인정보/credential 수집: 없음

## 확인된 취약점

| ID | 제목 | 심각도 | 신뢰도 |
|---|---|---|---|
| JS-001 | Admin-prefixed API의 비인증 애플리케이션 버전 노출 | Low | High |
| JS-002 | Password change credentials가 GET query string에 포함됨 | Medium | High |
| JS-003 | Search query parameter의 DOM XSS | High | High |
| JS-004 | Invalid redirect 오류의 내부 stack trace 노출 | Low | High |
| JS-005 | Product search parameter의 SQL injection | High | High |
| JS-006 | Basket 및 BasketItem horizontal authorization bypass | Medium | High |

상세 보고서: `reports/JS-001-unauthenticated-version-disclosure.md`, `reports/JS-002-passwords-in-get-query.md`, `reports/JS-003-search-dom-xss.md`, `reports/JS-004-verbose-error-stack-disclosure.md`, `reports/JS-005-product-search-sql-injection.md`, `reports/JS-006-basket-horizontal-authorization-bypass.md`

## 관찰된 hardening gap

- root HTML에 `Content-Security-Policy` 부재
- `Referrer-Policy` 부재
- `Permissions-Policy` 대신 deprecated `Feature-Policy`만 존재
- bearer token을 `localStorage`에 보관하고 JavaScript가 읽음: XSS 발생 시 token 탈취 영향을 확대할 가능성

이 항목들은 독립적으로 악용 가능한 취약점으로 확정하지 않았다.

## 발생 가능성이 있으나 미검증인 취약점

| 잠재 항목 | 근거 | 현재 판정/검증 조건 |
|---|---|---|
| product search SQLi의 추가 영향 | boolean row return까지 확인 | 비공개 data extraction, auth bypass, write 영향은 `NOT TESTED` |
| IDOR/BOLA의 추가 영향 | basket 및 BasketItem cross-account read 확인 | cross-account write, order/address/payment는 `NOT TESTED` |
| 수직 권한 우회 | administration/accounting route 관찰 | `NOT TESTED`; 역할별 계정과 승인 필요 |
| JWT/session 및 `X-User-Email` 신뢰 문제 | bearer token과 client-controlled email header 관찰 | backend 신뢰 여부 `UNKNOWN` |
| 약한 password policy | registration client minimum length 5 | backend enforcement `UNKNOWN` |
| 사용자 열거/보안 질문 노출 | 이메일별 질문 조회, 응답 유무에 따른 UI 분기 | `SUSPECTED`; 소유한 존재/미존재 주소 비교 필요 |
| admin feedback stored XSS | comment에 `bypassSecurityTrustHtml()` 적용 | `SUSPECTED`; synthetic feedback 저장·admin render 미검증 |
| data-export response HTML injection | API `userData`를 새 창의 `document.write()`에 전달 | `POTENTIAL`; 응답 escaping·attacker control `UNKNOWN` |
| upload 검증/parser 결함 | `/file-upload`가 client에서 XML·ZIP·YAML 허용 | `POTENTIAL`; server-side validation/parsing `UNKNOWN` |
| CSRF | state-changing 기능 존재 | auth transport별 backend 방어 `UNKNOWN` |
| SSRF, traversal/LFI | 관련 가능 입력면 일부 관찰 | 유효 source-to-sink 근거 없음; `NOT TESTED` |
| chatbot prompt/tool abuse | `/rest/chat` 관찰 | tool/side effect 불명; `NOT TESTED` |

## 테스트 결과를 과장하지 않은 항목

- 공개 상품 API의 ACAO `*`: 공개 데이터이고 credentials 허용이 없어 현재 증거로는 CORS 취약점 아님
- search inert marker: 미반사였으나 전체 XSS 부재를 의미하지 않음
- `limit=1` 무시: 동작 이상은 관찰했지만 현재 응답 규모에서 보안 영향 미입증
- application configuration endpoint: 도구가 빈 result를 반환해 `INCONCLUSIVE`
- `/main.js.map`: source map이 아니라 HTML fallback으로 확인
- anonymous `/rest/user/whoami`: 빈 user object만 반환해 user data 노출 없음
- login `redirectUrl`: Angular internal navigation만 관찰돼 open redirect로 보고하지 않음
- `/redirect?to=`: unrecognized external URL은 406, inert HTML marker는 encoding됨

## 제한 사항

- source code를 사용하지 않은 blackbox 범위
- 승인된 synthetic account 2개만 사용; credentials를 보존하지 않아 후속 account test에는 새 계정과 승인 필요
- 승인된 SQLi 2건과 synthetic account boundary workflow만 실행; 수직 권한·cross-account write 등은 미실행
- 자동 scanner/crawler 미사용

## 권고 우선순위

1. `P0`: product search를 parameterized query/prepared statement로 전환하고 detailed database error·SQL문 응답 제거
2. `P0`: search DOM XSS의 `bypassSecurityTrustHtml()` 제거, query를 text binding으로 출력
3. `P1`: basket 및 BasketItem 조회에서 token subject와 object owner/BasketId를 server-side로 대조
4. `P1`: password change를 body 기반 `POST`/`PUT`으로 전환하고 URL·APM·proxy log의 credential 노출 여부 점검
5. `P1`: production 오류 응답에서 stack trace, absolute path 및 framework banner 제거
6. `P2`: 정확한 patch version endpoint를 인증 또는 비공개화
7. `Defense-in-depth`: CSP·Referrer-Policy·Permissions-Policy 적용 및 JavaScript-readable token storage 축소

승인된 high-risk follow-up은 완료됐다. SQLi boolean row-return과 synthetic A/B basket authorization boundary 결과가 각 finding에 반영됐다.
