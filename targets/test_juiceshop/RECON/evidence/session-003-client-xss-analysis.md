# SESSION-003 deployed-client XSS analysis

- 기록 시각: 2026-11-11T18:09:45Z 이후
- 자산: `http://localhost:3000/main.js`
- 도구: Burp MCP 1회 수집 후 offline analysis
- active request: request 14 / 120
- executable payload 전송/브라우저 실행: 없음

## Search DOM XSS dataflow

Source:

```javascript
let e = this.route.snapshot.queryParams.q
```

Transform and trust bypass:

```javascript
e = e.trim()
this.searchValue = this.sanitizer.bypassSecurityTrustHtml(e)
```

Sink:

```text
[innerHTML] = searchValue
```

배포 bundle의 template에서는 search result heading에 `searchValue`가 `innerHTML`로 바인딩된다. `bypassSecurityTrustHtml()` 사용으로 Angular HTML sanitizer가 의도적으로 우회된다.

같은 bundle에서 authentication token을 다음과 같이 읽는 동작을 관찰했다.

```javascript
localStorage.getItem("token")
```

따라서 origin 내 script execution이 발생하면 token 접근으로 이어질 수 있다.

## Suspected admin stored XSS

administration component에서 API로 받은 feedback comment에 다음 동작을 수행한다.

```javascript
i.comment = this.sanitizer.bypassSecurityTrustHtml(i.comment)
```

comment가 template의 HTML sink에 사용되는 구조이나, synthetic feedback 저장과 admin rendering을 검증하지 않았으므로 `SUSPECTED`로 유지한다.

## Redirect review

login의 `redirectUrl`은 Angular Router의 `navigateByUrl()`로 전달된다. deployed client evidence만으로 외부 origin 이동을 입증하지 못해 open redirect finding으로 보고하지 않는다.

## Password-reset account enumeration surface

forgot-password component는 입력한 이메일을 `securityQuestionService.findBy()`에 전달한다. 응답이 있으면 질문 문자열을 화면 상태에 저장하고 답변·새 비밀번호 입력을 활성화하며, 응답이 없으면 입력을 비활성화한다.

```javascript
this.securityQuestionService.findBy(this.emailControl.value)
// response exists: this.securityQuestion = e.question; controls enable()
// response absent: controls disable()
```

reset 요청은 다음 필드를 사용한다.

```javascript
{ email, answer, new, repeat }
```

등록 이메일 존재 여부에 따른 backend 응답 차이와 질문 노출을 실제 계정으로 비교하지 않았다. 따라서 사용자 열거 및 보안 질문 노출 가능성은 `SUSPECTED`이며, 확정 취약점으로 보고하지 않는다.

## Complaint file-upload attack surface

complaint component는 bearer token과 함께 `/file-upload`를 사용하며, client-side uploader 설정에서 다음 MIME과 최대 크기를 허용한다.

```text
application/pdf, application/xml, text/xml,
application/zip, application/x-zip-compressed, multipart/x-zip,
application/yaml, application/x-yaml, text/yaml, text/x-yaml
maxFileSize: 100000 bytes
```

MIME·크기 필터는 배포된 JavaScript client에 구현되어 있어 직접 HTTP 요청으로 우회 가능하다. 다만 서버 측 확장자/MIME/magic-byte 검증, 압축 해제, XML/YAML 파싱 여부는 확인하지 않았다. 파일 업로드는 write 및 parser 영향 가능성이 있어 승인 없이 실행하지 않았고, 관련 취약점은 `POTENTIAL / NOT TESTED`로 유지한다.

## Data-export response HTML sink

인증 사용자용 data-export component는 `POST /rest/user/data-export` 응답의 `userData`를 새 창의 document에 직접 쓴다.

```javascript
this.userData = e.userData
window.open("", "_blank", "width=500")?.document.write(this.userData)
```

`document.write()`는 HTML parser sink이지만, `userData`의 실제 형식과 escaping, 공격자 제어 필드 포함 여부를 계정으로 확인하지 않았다. 따라서 authenticated response-based DOM/stored XSS 가능성은 `POTENTIAL / NOT TESTED`이다.

