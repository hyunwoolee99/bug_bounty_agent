# SESSION-001 tool failures

## Organizer history timeout

- 작업: `localhost:3000` regex로 Organizer read-only 조회
- 오류: `timed out awaiting tools/call after 60s`
- 결과: `INCONCLUSIVE`
- 재시도: 하지 않음

## Application configuration empty result

- 작업: `GET /rest/admin/application-configuration`
- 도구 결과: content가 비어 있어 HTTP status/body를 파싱할 수 없음
- 결과: `INCONCLUSIVE`
- active request: request 9 / 120
- 재시도: ambiguous active outcome이므로 하지 않음
- 부작용: 관찰되지 않음

