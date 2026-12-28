# SESSION-002 sanitized authentication-flow evidence

- 기록 시각: 2026-11-11T18:09:45Z
- 도구: Burp MCP
- 자산: `http://localhost:3000`
- active request: requests 11~13
- 계정/token/password 생성 또는 사용: 없음

## Deployed client registration flow

`main.js`에서 다음 registration payload 구성을 관찰했다.

```text
email
password
passwordRepeat
securityQuestion
securityAnswer
```

client-side password validation은 minimum 5, maximum 40자로 구성되어 있다. backend validation은 확인하지 않았다.

## Deployed client user service

`chunk-XRB2Q2WI.js`에서 다음 endpoint를 관찰했다.

```text
POST /api/Users/
POST /rest/user/login
GET  /rest/user/change-password?current=<current>&new=<new>&repeat=<repeat>
POST /rest/user/reset-password
GET  /rest/user/whoami
GET  /rest/user/authentication-details/
```

민감 값은 보존하지 않았으며, 위 placeholder는 deployed client의 parameter 위치만 나타낸다.

핵심 client 구현:

```javascript
changePassword(e) {
  return this.http.get(
    this.hostServer + "/rest/user/change-password?current=" + e.current +
    "&new=" + e.new + "&repeat=" + e.repeat
  )
}
```

## Anonymous whoami baseline

```http
GET /rest/user/whoami HTTP/1.1
Host: localhost:3000
Accept: application/json
```

```http
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8

{"user":{}}
```

anonymous response에 사용자 데이터는 없었다.

