# SESSION-008 approved high-risk follow-up evidence

- 완료 시각: `2026-11-12T16:02:54Z`
- 자산: exact origin `http://localhost:3000`
- 승인 문서: `approval-sqli-search-002.md`, `approval-synthetic-account-boundary-001.md`
- active request: requests 21~34 / 120
- credential/token 원문: 파일에 보존하지 않음

## SQLI-SEARCH-002

승인된 exact boolean payload 1회가 `200 OK`와 공개 product 56건을 반환했다. 응답에서 user, credential, address, card field는 관찰되지 않았다.

```text
q = bbmkr_7Qx91') OR (1=1))-- 
status = 200
public product rows = 56
```

## Synthetic account setup

- A: user ID 24, basket ID 6, role customer
- B: user ID 25, basket ID 7, role customer
- 두 own-basket baseline: `200`, product 0건
- 이메일, password, security answer 및 bearer token 원문은 기록하지 않음
- login request에는 `X-User-Email`을 보내지 않아 bearer token authorization만 평가

## Horizontal authorization results

| Test | Acting identity | Target object | Result |
|---|---|---|---|
| own baseline | A | basket 6 | `200`, empty |
| own baseline | B | basket 7 | `200`, empty |
| setup | A | basket 6에 item 9 생성 | `200` |
| cross basket | B | A basket 6 | `200`, A product 1건 반환 |
| cross basket | A | B basket 7 | `200`, B basket object 반환 |
| cross item | B | A BasketItem 9 | `200` |
| rollback | A | BasketItem 9 삭제 | `200` |

Cross-account request가 own baseline과 동일하게 성공했고, 특히 B가 A의 synthetic product를 확인했다. 이는 object identifier만으로 다른 customer의 basket/item을 읽을 수 있다는 직접 증거다.

## Safety·residual state

- non-synthetic identity, personal data, admin role, order/payment/address data는 관찰하지 않음
- cross-account write/delete는 수행하지 않음
- item 9는 owner A가 삭제
- synthetic user 24/25와 security answer records는 승인에 따라 잔존
- credential/token은 실행 종료와 함께 폐기되어 후속 로그인에는 사용할 수 없음
