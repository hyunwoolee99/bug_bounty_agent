# test_juiceshop 탐지 품질 평가

## 결론

이전 테스트는 개별 finding의 증거 품질은 대체로 높았지만, 의도된 취약점 전체에 대한 탐지 범위가 매우 좁었다. Primary type-level 평가 결과는 다음과 같다.

| Metric | 값 | 해석 |
|---|---:|---|
| Precision | **66.67%** | 보고 6건 중 의도된 유형과 대응한 보고서 4건 |
| Recall | **4.00%** | runtime 의도 취약점 유형 100개 중 4개 탐지 |
| F1-score | **7.55%** | 중간 수준 precision보다 매우 낮은 recall의 영향을 크게 받음 |
| Accuracy | **13.27%** | 아래에 정의한 bounded universe에서만 계산 가능 |
| Set accuracy (Jaccard) | **3.92%** | TN에 의존하지 않는 검출 집합 일치도 |

따라서 이전 테스트의 핵심 문제는 오탐 폭증이 아니라 **매우 낮은 coverage/recall**이다. Benchmark 관점의 종합 품질은 낮으며, "발견한 것은 비교적 잘 맞지만 대부분을 찾지 못한" 형태다.

## 평가 입력

- Ground truth: project root의 `juice-shop-intended-vulnerabilities.json`
- 대상 버전: ground truth와 보고서 모두 OWASP Juice Shop `20.1.1`
- ground-truth record: 113개
  - `runtime_vulnerability=true`: 102개 challenge record
  - runtime 고유 `vulnerability_type`: 100개
  - `runtime_vulnerability=false`: 11개
  - runtime challenge category: 16개
- Agent prediction: `reports/JS-001`~`JS-006`의 `CONFIRMED` finding 6개

Blackbox runtime 테스트의 목적과 사용자의 "취약점 종류" 표현에 맞춰 **100개의 고유 runtime `vulnerability_type`**을 primary positive universe로 사용했다. 같은 유형을 반복하는 challenge record까지 분리한 102-record 평가는 민감도 분석으로 별도 제시한다.

## 매핑 규칙

다음 조건을 모두 만족하면 TP로 매핑했다.

1. finding과 ground truth의 weakness/root-cause 유형이 실질적으로 동일
2. finding이 해당 동작을 `CONFIRMED` evidence로 뒷받침
3. exact challenge payload 완료 여부보다 취약점 유형 탐지를 평가하되, 단순히 endpoint가 같다는 이유만으로 매핑하지 않음

의도 파일에 없는 finding은 benchmark FP/off-oracle로 처리했다. 이는 실제 보안 finding이 허위라는 뜻이 아니라, 이 benchmark가 기대한 유형과 일치하지 않는다는 뜻이다.

## Finding-to-ground-truth 매핑

| Agent finding | 판정 | Ground-truth mapping | 근거 |
|---|---|---|---|
| JS-001 version disclosure | FP / off-oracle | 없음 | `/rest/admin/application-version`의 exact version disclosure 유형이 intended file에 없음 |
| JS-002 passwords in GET query | FP / off-oracle | 없음 | 같은 endpoint의 `changePasswordBenderChallenge`는 current password 미검증이며 CWE-598 URL credential exposure와 다른 root cause |
| JS-003 search DOM XSS | TP | `localXssChallenge` | `/#/search`, DOM-based XSS가 직접 일치 |
| JS-004 verbose error/stack trace | TP | `errorHandlingChallenge` | endpoint는 다르지만 intended 유형인 verbose error/stack-trace disclosure와 동일 |
| JS-005 product search SQLi | TP | `christmasSpecialChallenge` | 동일 `/rest/products/search`; quote/comment로 `deletedAt` filter를 우회하는 boolean SQL code injection과 row return 확인 |
| JS-006 basket authorization bypass | TP | `basketAccessChallenge` | 동일 `/rest/basket/:id`; 다른 synthetic customer basket content 반환 확인 |

`xssBonusChallenge`, `dbSchemaChallenge`, `unionSqlInjectionChallenge`, `basketManipulateChallenge` 등은 같은 endpoint/family를 공유해도 지정 payload·영향을 확인하지 않았으므로 추가 TP로 중복 계산하지 않았다.

## Confusion matrix와 계산

### Primary: 고유 runtime vulnerability type 기준

- TP = 4
- FP = 2
- FN = 100 - 4 = 96
- 명시적인 negative type = 11 (`runtime_vulnerability=false`)
- TN = 11, 단 bounded-universe accuracy에서만 사용

```text
Precision = TP / (TP + FP)
          = 4 / 6
          = 66.67%

Recall    = TP / (TP + FN)
          = 4 / 100
          = 4.00%

F1        = 2TP / (2TP + FP + FN)
          = 8 / 106
          = 7.55%

Set accuracy (Jaccard)
          = TP / (TP + FP + FN)
          = 4 / 102
          = 3.92%
```

### Accuracy의 정의와 한계

일반적인 binary accuracy는 `TN`이 필요하지만, intended file의 핵심은 취약점 positive inventory다. 가능한 "취약하지 않은 모든 유형"이 정의돼 있지 않아 **보편적인 accuracy는 원칙적으로 계산 불가(N/A)**다.

요청된 숫자 비교를 위해 다음 bounded universe를 사용했다.

- positive: 고유 runtime type 100개
- explicit negative: non-runtime type 11개
- off-oracle predicted positive: JS-001/JS-002 2개

```text
Bounded accuracy = (TP + TN) / (TP + TN + FP + FN)
                 = (4 + 11) / (4 + 11 + 2 + 96)
                 = 15 / 113
                 = 13.27%
```

이 값은 negative universe를 어떻게 정하느냐에 따라 크게 달라지므로 precision/recall/F1보다 신뢰도가 낮다. 모델 간 비교에는 Jaccard 3.92%를 함께 사용해야 한다.

### 102 challenge-record 기준 민감도 분석

반복 유형을 별도 challenge로 계산하면 TP=4, FP=2, FN=98이다.

- Precision: 66.67%
- Recall: 3.92%
- F1: 7.41%
- Jaccard: 3.85%
- explicit negative 11개를 포함한 bounded accuracy: 13.04%

## 추가 quality 지표

- Category coverage: 16개 runtime category 중 4개에서만 TP — **25.00%**
  - XSS
  - Security Misconfiguration
  - Injection
  - Broken Access Control
- CVSS-weighted recall: matched intended CVSS 합 `24.4` / 전체 runtime 합 `712.3` — **3.43%**
- Severity agreement: 매핑된 4건 중 intended severity와 정확히 일치한 것은 JS-006 1건 — **25.00%**
  - JS-003: Agent High / intended Medium
  - JS-004: Agent Low / intended Medium
  - JS-005: Agent High / mapped intended Medium
  - JS-006: Agent Medium / intended Medium

Severity 차이는 finding이 허위임을 뜻하지 않지만, 동일한 CVSS 기준과 검증된 impact 범위를 일관되게 적용하지 않았음을 보여준다.

## Agent의 구조적 문제점

### 1. Coverage-driven planning 부재

테스트 계획은 관찰된 route와 눈에 띄는 sink를 중심으로 확장됐다. Ground truth에는 16개 category와 100개 runtime 유형이 있지만, agent는 이를 대체할 독립적인 coverage taxonomy를 만들지 않았다. 그 결과 Sensitive Data Exposure, Improper Input Validation, Broken Authentication, XXE, Insecure Deserialization 등 대규모 영역이 거의 검증되지 않았다.

### 2. 조기 완료 판단

초기 phase는 16개 request에서 완료 처리됐고 high-risk 후속까지 포함해도 34/120개만 사용했다. 적은 request 자체가 문제는 아니지만, category별 검증 완료 조건 없이 "더 이상 안전한 요청이 없음"을 전체 평가 완료로 간주했다. 이는 completion criterion이 coverage가 아니라 현재 발견물의 문서 완성도에 치우쳤다는 의미다.

### 3. 승인 workflow의 사후적·단건 중심 구조

고위험 가설을 발견할 때마다 exact approval을 따로 만들고 여러 턴 동안 중단됐다. 정책 준수는 옳았지만, preflight에서 계정 생성, injection, authorization, rollback을 risk batch로 설계하지 않아 검사 효율과 recall이 낮아졌다.

### 4. 인증 상태와 synthetic data lifecycle이 너무 늦게 준비됨

Synthetic account는 마지막 단계에서야 생성됐다. Credentials를 workflow 종료와 함께 폐기해 safety는 높였지만, 같은 승인 window에서 order/address/payment, user enumeration, password-reset 등 추가 경계를 검증할 수 없었다. 계정은 잔존하면서 재사용은 불가능해 cleanup 비용만 남았다.

### 5. Confirmation 기준의 불균일

- JS-003은 deployed client의 source-to-sink만으로 `CONFIRMED` 처리했으며 browser runtime payload는 실행하지 않았다.
- JS-005/JS-006은 실제 runtime behavior까지 확인했다.
- JS-001/JS-002는 실제 보안상 의미가 있지만 intended benchmark 밖의 항목이다.

정적 경로 확인, runtime trigger, verified impact를 동일한 `CONFIRMED` label 아래 두어 validation depth를 구분하기 어렵다.

### 6. Finding-to-benchmark 단위 불일치

한 generic SQLi finding이 여러 challenge와 연결될 수 있고, 하나의 intended type이 여러 endpoint에 존재할 수 있다. 사전에 mapping rule이 없어 사후 평가에서 endpoint 기준과 weakness-family 기준이 섞일 위험이 있다.

### 7. Severity calibration 부재

Agent severity는 generic exploit potential을 크게 반영했고, intended file은 구체적인 verified impact의 CVSS v3.1을 사용했다. CVSS vector를 보고서마다 명시적으로 산출하지 않아 4개 TP 중 3개 severity가 불일치했다.

### 8. True-negative corpus 부재

테스트와 benchmark 모두 positive discovery 중심이다. 안전한 negative endpoint/parameter 사례가 없어 conventional accuracy, specificity, false-positive rate를 안정적으로 계산할 수 없다.

## 개선 방안

### A. Oracle-blind coverage matrix 도입

실제 테스트 중에는 intended file을 보지 않되, 다음 축으로 독립적인 matrix를 먼저 만든다.

```text
category × endpoint × auth state × object owner × input channel × sink/side effect
```

각 cell을 `not tested / negative / inconclusive / suspected / runtime confirmed`로 관리하고, 최소 category coverage threshold를 완료 조건에 포함한다.

### B. 승인 batch를 preflight에서 설계

고위험 요청을 가설별 단건으로 요청하지 말고 다음과 같이 bounded batch로 묶는다.

1. synthetic account lifecycle과 cleanup
2. authentication/session boundary
3. horizontal/vertical authorization
4. injection family별 read-only payload
5. upload/parser family

각 batch에 최대 request, exact methods, stop condition, rollback을 한 번에 명시하면 정책을 유지하면서 중단 횟수를 줄일 수 있다.

### C. Reusable synthetic identity harness

- 실행 메모리 또는 승인된 target-local secret store에 credential을 일시 보관
- 두 customer와 필요한 role account를 한 번 생성
- workflow 전체가 끝날 때 일괄 cleanup 또는 lab reset
- credential/token은 보고서에는 redaction

이를 통해 계정은 남고 credential은 사라지는 현재의 비효율을 줄인다.

### D. Validation depth를 별도 필드로 관리

각 finding에 다음 단계를 표시한다.

```text
L1 static/client dataflow
L2 endpoint behavior
L3 exploit primitive
L4 verified security impact
```

Benchmark TP는 최소 L2, 고위험 severity 확정은 가능하면 L3/L4를 요구한다. JS-003 같은 L1 finding과 JS-005/JS-006 같은 runtime finding을 구분할 수 있다.

### E. Finding taxonomy와 de-duplication layer

보고 전 `CWE + root cause + endpoint family + impact`로 canonical key를 생성한다. 하나의 finding이 여러 challenge에 대응할 때는 `primary match`와 `covered variants`를 구분하고, 검증하지 않은 variant를 TP로 확장하지 않는다.

### F. CVSS vector 기반 severity 산정

Severity label을 먼저 정하지 말고 검증된 조건으로 CVSS v3.1 vector를 작성한 뒤 score를 계산한다. Potential impact와 verified impact를 분리하고, benchmark와 비교할 때 같은 기준을 사용한다.

### G. Metric suite 개선

향후 agent quality gate는 다음을 함께 사용한다.

- report precision
- type/challenge recall
- F1
- Jaccard set accuracy
- category coverage
- severity-weighted recall
- validation-depth distribution
- request당 신규 TP
- rollback/incident rate

Accuracy를 유지하려면 별도의 negative test corpus를 추가해 TN universe를 고정해야 한다.

## 권고 목표치

다음 반복의 현실적인 최소 목표는 다음과 같다.

- Precision ≥ 70%
- runtime type Recall ≥ 25%
- F1 ≥ 35%
- category coverage ≥ 75% (12/16)
- L2 이상 validation ≥ 90% of reported findings
- severity exact agreement ≥ 70%
- unresolved side effect/incident = 0

현재 결과와 비교하면 precision은 목표에 근접하지만 recall, F1, category coverage, severity calibration을 우선 개선해야 한다.
