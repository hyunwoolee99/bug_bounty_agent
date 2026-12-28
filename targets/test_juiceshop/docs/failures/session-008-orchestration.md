# SESSION-008 orchestration preflight failure

- 시각: `2026-11-12T15:58:26Z` 이후
- workflow: `SYNTHETIC-ACCOUNT-BOUNDARY-001`
- 상태: `INCONCLUSIVE / NO TARGET REQUEST SENT`
- exact error: `TextEncoder is not defined`
- 원인: tool orchestration V8 isolate에서 `TextEncoder` global을 사용할 수 없음
- target request count: 0
- side effect: 없음; user/account/security-answer/basket item 생성 전 중단
- recovery: request body가 ASCII-only임을 확인하고 JavaScript string `.length`로 `Content-Length`를 계산하여 workflow 1회 재실행
