# JS-001 — Admin-prefixed API의 비인증 애플리케이션 버전 노출

## 요약

`GET /rest/admin/application-version`은 인증 없이 정확한 애플리케이션 버전 `20.1.1`을 반환한다. 공격자는 이를 배포 fingerprinting과 버전별 공격 표적화에 사용할 수 있다.

- 상태: `CONFIRMED`
- 심각도: `LOW`
- 신뢰도: `HIGH`
- 분류: CWE-200
- 대상: `http://localhost:3000`
- 확인 버전: `20.1.1`

## 선행 조건과 위치

- 인증/계정: 불필요
- endpoint: `GET /rest/admin/application-version`

## 기대 동작

비인증 사용자에게 정확한 patch version을 노출하지 않거나 admin namespace에 인증·권한 검사를 적용해야 한다.

## 실제 동작과 최소 PoC

```http
GET /rest/admin/application-version HTTP/1.1
Host: localhost:3000
Accept: application/json
Connection: close
```

```http
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8

{"version":"20.1.1"}
```

## 검증된 영향

- anonymous remote 사용자가 정확한 배포 버전을 확인 가능
- 버전 기반 reconnaissance 비용 감소

특정 CVE나 추가 exploit chain은 검증하지 않았다.

## 근본 원인

version metadata endpoint에 인증/권한 검사가 없고 semantic version을 그대로 반환한다.

## 권고

- 외부 사용에 불필요하면 endpoint 제거
- 필요하면 admin 인증·권한 적용
- 일반 UI에는 정확한 patch version 대신 제품명 또는 release channel만 제공
- 정확한 build/version은 운영자 전용 endpoint나 내부 telemetry로 제한

## 증거와 제한

- evidence: `RECON/evidence/session-001-baseline.md`
- blackbox 확인, 요청 1회
- version disclosure 이외 영향은 검증하지 않음

