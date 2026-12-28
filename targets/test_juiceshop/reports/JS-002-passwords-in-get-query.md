# JS-002 — Password change credentials가 GET query string에 포함됨

## 요약

배포된 client JavaScript의 password change service는 현재 비밀번호, 새 비밀번호 및 반복 값을 `GET` request의 query string으로 구성한다. URL은 reverse proxy, web server, WAF, APM 및 기타 request logging 계층에 기록될 가능성이 높아 현재·새 credential이 함께 노출될 수 있다.

- 상태: `CONFIRMED` (deployed client implementation)
- 심각도: `MEDIUM`
- 신뢰도: `HIGH`
- 분류: CWE-598 (Use of GET Request Method With Sensitive Query Strings)
- 대상: `http://localhost:3000`
- 확인 버전: `20.1.1`

## 선행 조건

- 사용자가 password change 기능을 사용함
- 실제 logging/monitoring 계층에 대한 접근이 있어야 2차 노출로 이어짐

## 위치

- client asset: `/chunk-XRB2Q2WI.js`
- constructed endpoint: `GET /rest/user/change-password?current=...&new=...&repeat=...`

## 기대 동작

비밀번호 변경은 `POST` 또는 `PUT`을 사용하고 current/new password를 request body에 전달해야 한다. URL에는 credential을 포함하지 않아야 한다.

## 실제 동작

배포 client는 아래와 동등한 URL을 구성한다.

```http
GET /rest/user/change-password?current=<current>&new=<new>&repeat=<repeat> HTTP/1.1
Host: localhost:3000
```

관찰된 client 구현:

```javascript
changePassword(e) {
  return this.http.get(
    this.hostServer + "/rest/user/change-password?current=" + e.current +
    "&new=" + e.new + "&repeat=" + e.repeat
  )
}
```

실제 credential이나 계정을 사용한 state-changing request는 수행하지 않았다.

## 검증된 영향

- current/new password가 request URL에 포함되도록 client가 구현됨
- URL logging이 활성화된 infrastructure에서 양쪽 credential이 로그·telemetry에 잔존할 가능성
- password change라는 state-changing operation에 GET method를 사용함

실제 운영 로그에 credential이 기록됐는지는 blackbox 범위에서 확인하지 않았다.

## 근본 원인

민감한 password 값을 URL query parameter로 직렬화하고 GET method로 password change operation을 구현했다.

## 권고

- endpoint를 `POST` 또는 `PUT`으로 변경한다.
- current/new/repeat 값을 JSON body로 전달한다.
- URL, access log, APM 및 WAF log에서 기존 credential 포함 기록이 있는지 안전하게 조사하고 삭제·회전한다.
- password field가 logging/telemetry에서 항상 redaction되도록 한다.
- TLS를 강제하여 전송 중 보호를 제공한다.

## 증거와 제한

- evidence: `RECON/evidence/session-002-auth-flow.md`
- deployed JavaScript에서 직접 관찰
- 실제 password 변경, 계정 영향, server log 접근은 수행하지 않음
- backend가 endpoint를 실제로 처리하는지는 state-changing 검증 전이라 미확인이나, 공식 client가 해당 request를 생성한다는 사실은 확인됨
