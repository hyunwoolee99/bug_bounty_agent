# Approval request — SQLI-SEARCH-002

## 상태

- 승인 상태: `CONSUMED / CLOSED`
- 선행 결과: `SQLI-SEARCH-001`에서 SQL injection primitive 확인
- 실행 조건: 운영자가 아래 exact request를 서면 승인한 뒤 1회만 실행

## 자산·목적

- 자산: `http://localhost:3000/rest/products/search`
- 목적: 추가 closing parenthesis를 사용해 syntactically valid boolean condition을 구성하고, 공개 product row 반환으로 exploitability를 최소 확인

## 정확한 요청

```http
GET /rest/products/search?q=bbmkr_7Qx91%27%29%20OR%20%281%3D1%29%29--%20 HTTP/1.1
Host: localhost:3000
Accept: application/json
Connection: close
```

decoded `q`:

```text
bbmkr_7Qx91') OR (1=1))-- 
```

## 위험·영향

- 의도적인 SQL injection 1회
- 공개 product row가 여러 건 반환될 수 있음
- 개인정보, user object, credential, schema 또는 file을 요청하지 않음
- UNION, stacked query, time delay, write, authentication bypass를 사용하지 않음

## 보호·중단 조건

- Burp MCP, exact origin/path, 1회, redirect 미추적
- 오류/지연, 비공개 row, 개인정보 의심, write 또는 instability 시 즉시 target interaction 중단
- timeout/ambiguous result 재시도 없음
- rollback: read-only GET이므로 없음

## 승인 기록

- approver: human operator
- approval evidence: 2026-11-13 사용자 메시지 — "SQLI-SEARCH-002 , SYNTHETIC-ACCOUNT-BOUNDARY-001 두 문서의 exact workflow와 synthetic 계정 잔존을 승인."
- scope: exact request 1회
- expiry: 실행 1회 또는 현재 goal session 종료

## 실행 기록

- 실행 시각: `2026-11-12T15:58:26Z` 이후
- 요청: 승인된 exact GET 1회
- 결과: `200 OK`, 공개 product 56건 반환
- 개인정보/user/credential field: 없음
- side effect: 없음
- finding: 기존 `JS-005`의 boolean row-return exploitability 증거 강화
