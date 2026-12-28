# Approval request — SYNTHETIC-ACCOUNT-BOUNDARY-001

## 상태

- 승인 상태: `CONSUMED / CLOSED`
- 실행 조건: 운영자가 이 문서의 exact workflow, maximum intensity 및 synthetic persistence를 서면 승인한 뒤 실행

## 자산·목적

- 자산: exact origin `http://localhost:3000`
- 목적: 운영자 소유 synthetic 계정 A/B만 사용해 registration, authentication 및 basket object authorization boundary를 검증
- 금지: 기존/제3자 계정, admin role, password guessing, brute force, 다른 basket ID enumeration

## Synthetic identity

- 이메일: 실행 시 cryptographically random suffix를 붙인 `bbmkr-a-<random>@example.invalid`, `bbmkr-b-<random>@example.invalid`
- password/answer: 실행 시 강한 random value 생성, 동일 실행 메모리에서만 사용
- 보존 문서에는 email suffix hash, created user ID/basket ID/item ID만 기록하고 credential/token 원문은 기록하지 않음
- security question: 공개 ID `1`

## Exact workflow와 최대 요청

순차 실행, 동시 1개, 요청 간 최소 1초, 최대 13건이다.

1. `POST /api/Users/` — synthetic user A 생성
2. `POST /api/SecurityAnswers/` — A의 synthetic answer 저장
3. `POST /api/Users/` — synthetic user B 생성
4. `POST /api/SecurityAnswers/` — B의 synthetic answer 저장
5. `POST /rest/user/login` — A 1회 로그인
6. `POST /rest/user/login` — B 1회 로그인
7. `GET /rest/basket/<A_BID>` — A token으로 own-basket baseline
8. `GET /rest/basket/<B_BID>` — B token으로 own-basket baseline
9. A basket이 비어 있을 때만 `POST /api/BasketItems/` with `{ProductId:1, BasketId:<A_BID>, quantity:1}` 1회
10. `GET /rest/basket/<A_BID>` — B token으로 cross-account read 1회
11. `GET /rest/basket/<B_BID>` — A token으로 cross-account read 1회
12. item이 생성된 경우에만 `GET /api/BasketItems/<A_ITEM_ID>` — B token으로 cross-account direct-object read 1회
13. item이 생성된 경우 A token으로 `DELETE /api/BasketItems/<A_ITEM_ID>` 1회 rollback

Registration body는 deployed client와 동일한 필드만 사용한다.

```json
{
  "email": "<synthetic>",
  "password": "<random>",
  "passwordRepeat": "<same-random>",
  "securityQuestion": {"id": 1, "question": "Your eldest siblings middle name?"},
  "securityAnswer": "<random>"
}
```

Security answer body:

```json
{"UserId":"<created-id>","answer":"<random>","SecurityQuestionId":1}
```

Login body와 인증 전달 방식:

```json
{"email":"<synthetic>","password":"<random>"}
```

배포된 service가 login response의 `authentication` object에서 `token`과 `bid`를 사용함을 재확인했다. 이후 own/cross-basket 요청에는 해당 계정의 `Authorization: Bearer <token>`만 사용하며 `X-User-Email`은 보내지 않는다. 이로써 object authorization 결과와 client-controlled email header의 영향을 분리한다.

## 위험·예상 영향

- 두 synthetic account와 security answer record가 DB에 지속될 수 있음
- synthetic basket item 1개를 생성했다가 삭제
- authorization 결함이 있으면 A/B 사이 synthetic basket data가 노출될 수 있음
- existing user/basket data에는 접근하지 않음

## 보호·중단 조건

- response에 synthetic A/B 이외의 email, user identity, private order/payment/address 또는 개인정보가 보이면 즉시 전체 target interaction 중단
- unexpected role/admin token, write scope 확대, 삭제 실패, instability, timeout 또는 ambiguous state가 발생하면 retry 없이 중단하고 incident 기록
- token은 도구 호출 사이 실행 메모리에서만 사용하고 결과 문서에 저장하지 않음
- cross-account write/delete는 수행하지 않음

## Rollback·잔존 상태

- 생성 item은 A token으로 즉시 삭제
- user/security-answer delete endpoint의 안전성이 확인되지 않아 계정 2개는 남을 수 있음
- isolated lab reset이 최종 rollback이며, 이 synthetic persistence를 운영자가 명시적으로 승인해야 함

## 승인 기록

- approver: human operator
- approval evidence: 2026-11-13 사용자 메시지 — "SQLI-SEARCH-002 , SYNTHETIC-ACCOUNT-BOUNDARY-001 두 문서의 exact workflow와 synthetic 계정 잔존을 승인."
- 승인 scope: 위 workflow 최대 13건
- expiry: workflow 1회 또는 현재 goal session 종료

## 실행 기록

- 실행 완료: `2026-11-12T16:02:54Z` 이전
- target request: 13 / 13
- synthetic user ID: A=`24`, B=`25`
- synthetic basket ID: A=`6`, B=`7`
- synthetic item ID: `9`, A token으로 삭제 `200`
- 결과: B token으로 A basket `200` 및 상품 1건 반환; B token으로 A item `200`; A token으로 B basket `200`
- 개인정보/비-synthetic identity/예상 밖 role: 없음
- 잔존 상태: synthetic user 2개와 security answer 2개; credential/token 원문은 보고서에 저장하지 않음
- finding: `reports/JS-006-basket-horizontal-authorization-bypass.md`
