# Approval request — SQLI-SEARCH-001

## 상태

- 승인 상태: `CONSUMED / CLOSED`
- agent self-approval: 금지
- 실행 가능 조건: 운영자가 아래 정확한 test를 서면으로 승인하고 승인 범위·만료를 이 문서에 기록한 뒤에만 실행

## 자산과 목적

- 자산: `http://localhost:3000/rest/products/search`
- 목적: 공개 상품 검색 parameter `q`의 SQL injection 가능성을 최소 요청으로 확인
- 근거: inert control `q=bbmkr_7Qx91`은 `200`과 빈 배열을 반환함

## 정확한 방법

승인 후 다음 URL-encoded GET을 1회만 전송한다.

```http
GET /rest/products/search?q=bbmkr_7Qx91%27%29%20OR%20%281%3D1%29--%20 HTTP/1.1
Host: localhost:3000
Accept: application/json
Connection: close
```

## 위험

- 의도적인 injection payload 사용
- backend query 오류 또는 예상보다 많은 public product row 반환 가능
- injection이 더 넓은 database access로 이어질 가능성은 검증하지 않으며 시도하지 않음
- uncertain impact이므로 root policy에 따라 `HIGH RISK`로 분류

## 예상 traffic/data 영향

- active request: 1건
- 예상 응답: 오류, 빈 결과 또는 공개 상품 목록
- 개인정보, credential, 다른 사용자 object를 요청하지 않음
- UNION, stacked query, time delay, schema enumeration, file access, write payload를 사용하지 않음

## 보호 조치

- Burp MCP만 사용
- exact origin과 exact path만 사용
- redirect 추적 금지
- response 1건을 받은 즉시 중단
- 오류 지연, instability, 개인데이터 의심, 비공개 row가 보이면 즉시 전체 target interaction 중단

## rollback 및 stop 조건

- GET read-only 검증으로 예상하며 별도 rollback 없음
- 예상치 못한 write/account 영향 발생 시 incident 기록 후 중단
- timeout 또는 ambiguous result이면 재시도하지 않음

## 시간 창과 승인 기록

- 실행 시간 창: `2026-11-12T15:44:51Z` 이후 현재 goal session 중 1회
- approver: human operator
- approval evidence: 2026-11-13 사용자 메시지 — "격리된 테스트 환경이므로 고위험 테스트를 승인. 해당 scope를 대상으로 고위험 테스트를 진행하여 취약점을 점검할 것."
- 승인 scope: 이 문서의 exact asset, exact URL-encoded GET 1회, 명시된 traffic/data 한도와 stop condition
- expiry: 이 요청 1회 실행 또는 현재 goal session 종료 중 먼저 도래하는 시점
- 비고: 이 승인은 다른 asset, payload, intensity 또는 technique의 자동 승인을 의미하지 않음

## 실행 기록

- 실행 시각: `2026-11-12T15:45:26Z`
- 요청 횟수: 1회
- 결과: `500 Internal Server Error`, `SQLITE_ERROR: incomplete input`
- 관찰: response의 `sql` 필드에서 payload가 parameterization 없이 `WHERE` 절에 결합되어 query 구조를 변경
- 부작용: 오류 응답 1건 외 없음; write, account action, 개인정보 접근 없음
- 재시도/추가 payload: 없음
- finding: `reports/JS-005-product-search-sql-injection.md`

