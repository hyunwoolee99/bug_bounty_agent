# JS-004 — Invalid redirect 오류가 내부 stack trace와 경로를 노출

## 요약

`/redirect`에 allowlist에 없는 URL을 전달하면 서버가 `406`을 반환하면서 Express 정보, 내부 absolute filesystem path, route/module 파일명 및 line number를 포함한 전체 stack trace를 응답한다.

- 상태: `CONFIRMED`
- 심각도: `LOW`
- 신뢰도: `HIGH`
- 분류: CWE-209 (Generation of Error Message Containing Sensitive Information)
- 대상: `http://localhost:3000/redirect`
- 확인 버전: application `20.1.1`, error page 표기 `Express ^4.22.1`

## 선행 조건

없음. 인증 없이 재현된다.

## 최소 PoC

```http
GET /redirect?to=https%3A%2F%2Fexample.invalid%2Fbbmkr HTTP/1.1
Host: localhost:3000
Connection: close
```

응답:

```http
HTTP/1.1 406 Not Acceptable
Content-Type: text/html; charset=utf-8
```

마스킹한 response evidence:

```text
OWASP Juice Shop (Express ^4.22.1)
at /home/<redacted>/.../build/routes/redirect.js:55:18
at /home/<redacted>/.../node_modules/express/lib/router/layer.js:95:5
at /home/<redacted>/.../build/routes/verify.js:226:5
at /home/<redacted>/.../build/lib/insecurity.js:218:5
```

## 검증된 영향

- unauthenticated attacker가 framework/version range를 확인 가능
- application의 directory layout, route/module 이름 및 line number 확인 가능
- 후속 공격에서 기술 stack fingerprinting과 코드 위치 추론에 활용 가능

filesystem 내용이나 source code 자체를 읽은 것은 아니다.

## 근본 원인

production error handler가 exception stack을 HTML response로 직접 노출한다.

## 권고

- production 환경에서는 generic error ID와 최소 메시지만 반환한다.
- stack trace, absolute path, module name 및 line number는 server-side restricted log에만 남긴다.
- centralized error middleware에서 환경별 response policy를 적용한다.
- framework/version banner를 error page에서 제거한다.

## 추가 검증

- arbitrary external redirect는 `406`으로 차단되어 open redirect는 확인되지 않음
- inert HTML marker는 entity encoding되어 error-page reflected HTML injection은 확인되지 않음

## 증거와 제한

- evidence: `RECON/evidence/session-004-redirect-error.md`
- stack의 사용자/환경 식별 path는 보고서에서 마스킹함
- redirect를 추적하지 않았고 외부 host에 request를 보내지 않음
