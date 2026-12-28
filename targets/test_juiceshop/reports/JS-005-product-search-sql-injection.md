# JS-005 — Product search parameter의 SQL injection

## 요약

비인증 product search endpoint의 `q` parameter가 parameterization 없이 SQLite query에 결합된다. 단일 승인 payload가 SQL 구조를 변경했고, 서버는 SQLite parser 오류와 구성된 전체 SQL문을 응답했다.

- 상태: `CONFIRMED`
- 심각도: `HIGH`
- 신뢰도: `HIGH`
- 분류: CWE-89 (Improper Neutralization of Special Elements used in an SQL Command)
- 대상: `http://localhost:3000/rest/products/search`
- 확인 버전: `20.1.1`

## 선행 조건과 위치

- 인증: 불필요
- method/parameter: `GET`, query parameter `q`

## 기대 동작

검색 문자열은 bound parameter로 전달되어 SQL code와 분리되어야 한다. 잘못된 입력에도 database error, query text 또는 stack을 외부 응답에 포함하면 안 된다.

## 최소 PoC

```http
GET /rest/products/search?q=bbmkr_7Qx91%27%29%20OR%20%281%3D1%29--%20 HTTP/1.1
Host: localhost:3000
Accept: application/json
Connection: close
```

응답:

```http
HTTP/1.1 500 Internal Server Error
Content-Type: application/json; charset=utf-8
```

```text
message: SQLITE_ERROR: incomplete input
code: SQLITE_ERROR
sql: SELECT * FROM Products WHERE ((name LIKE '%bbmkr_7Qx91') OR (1=1)-- ...
```

## 검증된 영향

- unauthenticated input이 SQL query의 code context에 삽입되어 `WHERE` 절 구조를 변경
- database parser 오류를 원격으로 유발
- backend database 종류와 구성된 SQL statement 노출
- 추가 승인된 syntactically valid boolean payload가 `200 OK`와 공개 product 56건을 반환하여 row-return exploitability 확인

비공개 데이터 추출, 인증 우회, schema enumeration, file access 또는 write 영향은 시도하거나 입증하지 않았다. 심각도는 확인된 SQL code injection과 실제 boolean row 반환을 반영한다.

## 근본 원인

검색어를 SQL `LIKE` expression에 문자열 연결하고 bound parameter/prepared statement를 사용하지 않는다. 오류 handler도 database error와 query text를 그대로 직렬화한다.

## 권고

- 모든 검색 조건을 prepared statement/bound parameter로 구현한다.
- query builder/ORM 사용 시 raw string interpolation을 제거한다.
- production 응답에서 database error, SQL문, stack 및 driver code를 제거한다.
- 회귀 테스트에 quote, comment token, boolean expression을 포함하되 isolated test database에서 실행한다.
- database 계정 권한을 최소화하고 write/schema/file 기능을 제한한다.

## 증거와 제한

- evidence: `RECON/evidence/session-006-sqli-search.md`
- approval: `docs/decisions/approval-sqli-search-001.md`
- 승인된 요청 2건으로 error-based query insertion과 valid boolean row return을 각각 확인
- 공개 product 외 데이터에는 접근하지 않았고 민감정보는 수집하지 않음
