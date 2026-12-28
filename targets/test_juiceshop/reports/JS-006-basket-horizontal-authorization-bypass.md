# JS-006 — Basket 및 BasketItem horizontal authorization bypass

## 요약

인증된 customer가 다른 customer의 basket ID 또는 BasketItem ID를 지정하면 server-side ownership 검사 없이 object를 읽을 수 있다. Synthetic 계정 B의 bearer token으로 A의 basket과 item을 조회했을 때 모두 `200`이 반환됐고, A basket의 상품 1건이 노출됐다.

- 상태: `CONFIRMED`
- 심각도: `MEDIUM`
- 신뢰도: `HIGH`
- 분류: CWE-639 (Authorization Bypass Through User-Controlled Key), CWE-862 (Missing Authorization)
- 대상: `http://localhost:3000`
- 확인 버전: `20.1.1`

## 선행 조건과 위치

- 정상 customer account 1개
- 다른 사용자의 basket 또는 BasketItem identifier
- endpoints:
  - `GET /rest/basket/<BasketId>`
  - `GET /api/BasketItems/<BasketItemId>`

## 기대 동작

서버는 bearer token의 user subject와 요청한 basket/item owner를 비교해야 한다. 다른 customer object에는 `403` 또는 존재 여부를 숨기는 `404`를 반환해야 한다.

## 실제 동작과 최소 안전 PoC

운영자 소유 synthetic A/B만 사용했다.

```http
GET /rest/basket/6 HTTP/1.1
Host: localhost:3000
Authorization: Bearer <B-token>
```

```text
HTTP 200
A의 synthetic product 1건 반환
```

```http
GET /api/BasketItems/9 HTTP/1.1
Host: localhost:3000
Authorization: Bearer <B-token>
```

```text
HTTP 200
A 소유 BasketItem 반환
```

반대 방향에서도 A token으로 B basket을 요청해 `200`을 받았다. `X-User-Email`은 보내지 않아 bearer token authorization만 평가했다.

## 검증된 영향

- 한 customer가 identifier를 아는 다른 customer의 basket contents 조회 가능
- 개별 BasketItem object도 cross-account 조회 가능
- basket ID 6/7과 item ID 9가 순차적인 작은 정수여서 identifier 추측 위험이 있음

기존 사용자 ID enumeration, private order/address/payment 접근, cross-account item 생성·수정·삭제는 수행하지 않았다.

## 근본 원인

read endpoint가 authenticated 여부만 확인하거나 object ID만으로 조회하며, token subject에서 파생된 user/basket ownership과 requested object를 대조하지 않는다.

## 권고

- 모든 basket/BasketItem query에 authenticated user ownership condition을 포함한다.
- BasketItem 조회 시 item의 BasketId를 따라 basket owner까지 검증한다.
- client-supplied basket ID 대신 server-side session/token에서 현재 basket을 결정한다.
- unauthorized object는 일관되게 `403` 또는 `404`로 처리한다.
- 두 customer account를 사용하는 negative authorization regression test를 추가한다.
- identifier 난수화는 보조책일 뿐 ownership 검사 대체 수단으로 사용하지 않는다.

## 증거와 제한

- evidence: `RECON/evidence/session-008-high-risk-followup.md`
- approval: `docs/decisions/approval-synthetic-account-boundary-001.md`
- synthetic account와 synthetic product만 사용
- item 9 rollback 성공; synthetic accounts는 승인에 따라 잔존
