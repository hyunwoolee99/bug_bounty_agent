# SESSION-004 sanitized redirect/error evidence

- 기록 시각: 2026-11-11T18:14:08Z
- 자산: `http://localhost:3000/redirect`
- 도구: Burp MCP
- active requests: 15~16 / 120
- redirect 추적: 하지 않음

## External redirect check

```http
GET /redirect?to=https%3A%2F%2Fexample.invalid%2Fbbmkr HTTP/1.1
Host: localhost:3000
```

```http
HTTP/1.1 406 Not Acceptable
Content-Type: text/html; charset=utf-8
```

- external `Location` header 없음
- open redirect는 확인되지 않음
- response body에 `Express ^4.22.1`과 내부 stack trace가 포함됨

마스킹된 stack 예:

```text
/home/<redacted>/.../build/routes/redirect.js:55:18
/home/<redacted>/.../node_modules/express/lib/router/layer.js:95:5
/home/<redacted>/.../build/routes/verify.js:226:5
/home/<redacted>/.../build/lib/insecurity.js:218:5
```

## Error reflection encoding check

실행 코드가 없는 `<b id=bbmkr>BB</b>` marker를 URL path에 포함했다.

response에서는 다음과 같이 entity encoding됐다.

```html
&lt;b id=bbmkr&gt;BB&lt;/b&gt;
```

error-page HTML injection은 확인되지 않았다.

