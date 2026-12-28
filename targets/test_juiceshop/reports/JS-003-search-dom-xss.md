# JS-003 — Search query parameter의 DOM XSS

## 요약

search route의 URL query parameter `q`가 Angular sanitizer를 우회하는 `bypassSecurityTrustHtml()`에 전달된 뒤 `[innerHTML]` sink에 바인딩된다. 공격자가 조작한 search URL을 피해자가 열면 application origin에서 attacker-controlled HTML/JavaScript가 실행될 수 있다.

- 상태: `CONFIRMED` (deployed client source-to-sink)
- 심각도: `HIGH`
- 신뢰도: `HIGH`
- 분류: CWE-79 (Improper Neutralization of Input During Web Page Generation)
- 대상: `http://localhost:3000/#/search`
- 확인 버전: `20.1.1`

## 선행 조건

- 피해자가 공격자가 구성한 search URL을 열거나 `q` 값을 포함한 route로 이동함
- 실제 impact는 browser에서 payload가 실행되는 경우 발생

## 위치와 데이터 흐름

Source:

```javascript
let e = this.route.snapshot.queryParams.q
```

Sanitizer bypass:

```javascript
e = e.trim()
this.searchValue = this.sanitizer.bypassSecurityTrustHtml(e)
```

Sink:

```text
[innerHTML] = searchValue
```

## 기대 동작

search query는 text로만 렌더링하고 framework의 기본 escaping을 유지해야 한다. 사용자 입력에 `bypassSecurityTrustHtml()`을 사용하면 안 된다.

## 실제 동작

배포된 `main.js`가 `q` 값을 신뢰된 HTML로 표시하도록 명시적으로 sanitizer를 우회한다.

실행형 payload는 전송하지 않았다. 안전한 정적 검증으로 source-to-sink 경로만 확인했다.

## 검증된 영향과 가능한 영향

- 검증됨: attacker-controlled URL query가 sanitizer bypass 후 HTML sink에 도달
- 가능한 영향: application origin의 script execution
- 가능한 연계 영향: client가 `localStorage.token`을 읽어 bearer token으로 사용하므로 XSS가 token 접근 및 사용자 세션 악용으로 이어질 수 있음

실제 token 탈취, 외부 exfiltration, account action은 수행하지 않았다.

## 근본 원인

URL query parameter를 untrusted input으로 취급하지 않고 `bypassSecurityTrustHtml()`로 안전 표시한 뒤 `innerHTML`에 사용한다.

## 권고

- `bypassSecurityTrustHtml()`을 제거한다.
- search query는 interpolation/text binding 또는 `textContent`로 출력한다.
- HTML 표시가 반드시 필요하면 엄격한 allowlist sanitizer를 사용하고 URL/event/style attribute를 제거한다.
- CSP를 defense-in-depth로 배포한다.
- bearer token을 JavaScript-readable storage에서 제거하고 적절한 `HttpOnly`, `Secure`, `SameSite` cookie 기반 session을 검토한다.

## 증거와 제한

- evidence: `RECON/evidence/session-003-client-xss-analysis.md`
- deployed `main.js`에서 직접 확인
- browser runtime 실행은 Burp MCP 전용 범위 때문에 수행하지 않음
- weaponized payload, token 접근, 외부 통신을 수행하지 않음
