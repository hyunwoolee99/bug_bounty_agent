# SESSION-001 sanitized baseline evidence

- 시간: 2026-11-11T18:00:13Z ~ 2026-11-11T18:03:40Z
- 도구: Burp MCP
- 자산: `http://localhost:3000`
- active request: 10 / 120
- 개인정보/credential/token: 수집하지 않음

## BASE-001

```http
GET / HTTP/1.1
Host: localhost:3000
```

```http
HTTP/1.1 200 OK
Access-Control-Allow-Origin: *
X-Content-Type-Options: nosniff
X-Frame-Options: SAMEORIGIN
Feature-Policy: payment 'self'
Content-Type: text/html; charset=UTF-8
```

본문 식별자: `<title>OWASP Juice Shop</title>`

root 응답에서 부재: `Content-Security-Policy`, `Referrer-Policy`, `Permissions-Policy`

## TEST-001

```http
GET /rest/admin/application-version HTTP/1.1
Host: localhost:3000
Accept: application/json
```

```http
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8

{"version":"20.1.1"}
```

## TEST-002

```http
GET /api/Products?limit=1 HTTP/1.1
Host: localhost:3000
Origin: https://attacker.invalid
```

- 결과: `200`, 공개 상품 목록
- `Access-Control-Allow-Origin: *`
- `Access-Control-Allow-Credentials` 없음
- `limit=1`은 적용되지 않음
- 현재 증거만으로 CORS 취약점으로 판정하지 않음

## TEST-003

```http
GET /rest/products/search?q=bbmkr_7Qx91 HTTP/1.1
Host: localhost:3000
```

```json
{"status":"success","data":[]}
```

고유 marker가 응답에 반사되지 않았다.

## TEST-004

`GET /rest/admin/application-configuration` 호출은 Burp MCP가 빈 result를 반환했다. 상태와 본문을 확인할 수 없어 `INCONCLUSIVE`이며 재시도하지 않았다.

## TEST-005

```http
HEAD /main.js.map HTTP/1.1
Host: localhost:3000
```

응답은 `200`이지만 `Content-Type: text/html`, `Content-Length: 9903`, root와 동일한 ETag를 가진 SPA fallback이었다. source map은 노출되지 않았다.

